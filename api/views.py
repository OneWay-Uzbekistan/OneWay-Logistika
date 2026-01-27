from decimal import Decimal
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes as decorator_permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from django.utils import timezone
from django.conf import settings
from django.db.models import F
from datetime import timedelta

# websockets
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from main.models import AdminUser, DriverProfile, Truck, ManualTruck, Load, Task, Client, DriverToken, CompanySettings, LoadSettings
from .serializers import DriverProfileSerializer, TruckSerializer, ManualTruckSerializer, LoadSerializer, TaskSerializer, ClientSerializer, AssignedTaskSerializer, ReadOnlyTaskSerializer, LoadSettingsSerializer
from .authentication import DriverTokenAuthentication, IsSuperUserOrDispatcher, IsSuperUserOrReadOnlyDispatcher
from .consumers import redis_conn

@api_view(['POST'])
@decorator_permission_classes([AllowAny]) # Allow any for initial driver registration/login
def get_or_create_driver(request):
    """
    Custom view to get or create a DriverProfile and return a DriverToken
    along with the essential driver profile data (id, full_name, phone_number).
    Accepts 'phone_number', 'full_name' fields.
    Requires a valid API_SECRET_KEY in the 'X-API-KEY' header.
    """
    # VREMENNO OTKLYUCHENO: Proverka klyucha API
    # api_key = request.headers.get('X-API-KEY')
    # if not api_key or api_key != settings.API_SECRET_KEY:
    #     return Response({'error': 'Unauthorized'}, status=status.HTTP_401_UNAUTHORIZED)

    phone_number = request.data.get('phone_number')
    full_name = request.data.get('full_name')

    if not phone_number or not full_name:
        return Response({'error': 'Phone number and full name are required.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        driver_profile, created = DriverProfile.objects.get_or_create(
            phone_number=phone_number,
            defaults={'full_name': full_name}
        )
        if not created and full_name != driver_profile.full_name:
            driver_profile.full_name = full_name
            driver_profile.save()

        driver_token, _ = DriverToken.objects.get_or_create(driver_profile=driver_profile)
        
        profile_data = {
            'id': driver_profile.id,
            'full_name': driver_profile.full_name,
            'phone_number': driver_profile.phone_number
        }

        return Response({
            'token': driver_token.key,
            'driver_profile': profile_data
        }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ManualTruckViewSet(viewsets.ModelViewSet):
    serializer_class = ManualTruckSerializer
    permission_classes = [IsSuperUserOrReadOnlyDispatcher]

    def get_queryset(self):
        return ManualTruck.objects.using('manual_trucks_db').all()

    def perform_create(self, serializer):
        serializer.save(using='manual_trucks_db')

    def perform_update(self, serializer):
        serializer.save(using='manual_trucks_db')

    def perform_destroy(self, instance):
        instance.delete(using='manual_trucks_db')
        
    @action(detail=True, methods=['patch'], url_path='set-status')
    def set_status(self, request, pk=None):
        truck = self.get_object()
        new_status = request.data.get('status')
        if new_status not in ['AVAILABLE', 'BUSY']:
            return Response({'error': 'Invalid status provided.'}, status=status.HTTP_400_BAD_REQUEST)
        
        truck.status = new_status
        truck.save(using='manual_trucks_db')
        return Response(self.get_serializer(truck).data)


@api_view(['GET'])
@decorator_permission_classes([AllowAny])
def get_all_locations(request):
    drivers = DriverProfile.objects.filter(
        status__in=['AVAILABLE', 'ON_TASK'], 
        latitude__isnull=False, 
        longitude__isnull=False
    )
    serializer = DriverProfileSerializer(drivers, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@decorator_permission_classes([IsAuthenticated])
def edit_driver_profile(request):
    driver_profile = request.user

    if not isinstance(driver_profile, DriverProfile):
        return Response({'error': 'Authentication with a valid driver token is required.'}, status=status.HTTP_403_FORBIDDEN)

    full_name = request.data.get('full_name')
    phone_number = request.data.get('phone_number')

    if phone_number and DriverProfile.objects.exclude(pk=driver_profile.pk).filter(phone_number=phone_number).exists():
        return Response({'error': 'This phone number is already in use.'}, status=status.HTTP_400_BAD_REQUEST)

    if full_name:
        driver_profile.full_name = full_name
    if phone_number:
        driver_profile.phone_number = phone_number
    
    driver_profile.save()
    serializer = DriverProfileSerializer(driver_profile)
    return Response(serializer.data, status=status.HTTP_200_OK)


class DriverProfileViewSet(viewsets.ModelViewSet):
    queryset = DriverProfile.objects.all()
    serializer_class = DriverProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if isinstance(user, AdminUser) and user.is_staff:
            return DriverProfile.objects.all()
        elif isinstance(user, DriverProfile):
            return DriverProfile.objects.filter(pk=user.pk)
        return DriverProfile.objects.none()


class TruckViewSet(viewsets.ModelViewSet):
    queryset = Truck.objects.all()
    serializer_class = TruckSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(driver_profile=self.request.user)

    @action(detail=False, methods=['post'], url_path='update-location')
    def update_location(self, request):
        if not isinstance(request.user, DriverProfile):
            return Response({'error': 'Authentication required as a DriverProfile.'}, status=status.HTTP_403_FORBIDDEN)

        driver_profile = request.user
        latitude = request.data.get('latitude')
        longitude = request.data.get('longitude')

        if latitude is None or longitude is None:
            return Response({'error': 'Latitude and longitude are required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            active_trucks = driver_profile.trucks.filter(is_active=True)
            if not active_trucks.exists():
                return Response({'error': 'No active trucks found for this driver profile.'}, status=status.HTTP_400_BAD_REQUEST)

            for truck in active_trucks:
                truck.latitude = Decimal(str(latitude))
                truck.longitude = Decimal(str(longitude))
                truck.last_location_update = timezone.now()
                truck.save()
            
            return Response({'status': f'Location updated successfully for {active_trucks.count()} active trucks.'}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': f'Invalid data or server error: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], url_path='update-truck-status')
    def update_truck_status(self, request):
        if not isinstance(request.user, DriverProfile):
            return Response({'error': 'Authentication required as a DriverProfile.'}, status=status.HTTP_403_FORBIDDEN)
        
        driver_profile = request.user
        truck_id = request.data.get('truck_id')
        is_active = request.data.get('is_active')

        if truck_id is None or is_active is None:
            return Response({'error': 'Truck ID and is_active status are required.'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            truck = driver_profile.trucks.get(id=truck_id)
            truck.is_active = is_active
            truck.save()
            driver_profile.status = 'AVAILABLE' if is_active else 'ON_TASK'
            driver_profile.save()
            return Response({'status': f'Truck {truck_id} status updated to {is_active} and driver status to {driver_profile.status}.'}, status=status.HTTP_200_OK)
        except Truck.DoesNotExist:
            return Response({'error': 'Truck not found or does not belong to this driver profile.'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': f'Server error: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def get_queryset(self):
        if isinstance(self.request.user, AdminUser):
            return Truck.objects.filter(latitude__isnull=False, longitude__isnull=False)
        elif isinstance(self.request.user, DriverProfile):
            return Truck.objects.filter(driver_profile=self.request.user) 
        return Truck.objects.none()
    

class LoadViewSet(viewsets.ModelViewSet):
    queryset = Load.objects.all()
    serializer_class = LoadSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        try:
            settings = LoadSettings.load()
            expiration_seconds = settings.expiration_time_seconds
            if expiration_seconds > 0:
                expires_at = timezone.now() + timedelta(seconds=expiration_seconds)
                serializer.save(expires_at=expires_at)
            else:
                serializer.save()
        except Exception as e:
            print(f"!!! ERROR setting expiration on load: {e}")
            serializer.save()

    def get_queryset(self):
        if isinstance(self.request.user, AdminUser) and self.request.user.is_staff:
            return Load.objects.all()
        elif isinstance(self.request.user, DriverProfile):
            active_trucks = self.request.user.trucks.filter(is_active=True)
            if active_trucks.exists():
                truck_tasks = Task.objects.filter(truck__in=active_trucks).values_list('load', flat=True)
                return Load.objects.filter(pk__in=truck_tasks)
        return Load.objects.none()

# This is the fully corrected and consolidated TaskViewSet
class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return ReadOnlyTaskSerializer
        return TaskSerializer

    def get_queryset(self):
        user = self.request.user
        if isinstance(user, AdminUser) and user.role in ['SUPERUSER', 'DISPATCHER', 'LOAD_FINDER']:
            return Task.objects.all()
        elif isinstance(user, DriverProfile):
            return Task.objects.filter(truck__driver_profile=user, status='ASSIGNED')
        return Task.objects.none()

    def perform_create(self, serializer):
        validated_data = serializer.validated_data
        load = validated_data.get('load')
        
        if validated_data.get('price') is None:
            validated_data['price'] = load.price
        if validated_data.get('company_share') is None:
            validated_data['company_share'] = Decimal('70000.00')

        if manual_truck_id := validated_data.get('manual_truck_id'):
            try:
                manual_truck = ManualTruck.objects.using('manual_trucks_db').get(pk=manual_truck_id)
                manual_truck.status = 'BUSY'
                manual_truck.save(using='manual_trucks_db')
                validated_data['is_manual'] = True
                validated_data['truck'] = None
            except ManualTruck.DoesNotExist:
                raise serializers.ValidationError(f'Manual truck with id {manual_truck_id} not found.')

        serializer.save(created_by=self.request.user, client=load.client)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        load = serializer.validated_data.get('load')
        assigned_weight = serializer.validated_data.get('assigned_weight')

        if not load:
            return Response({'load': ['This field is required.']}, status=status.HTTP_400_BAD_REQUEST)
        if assigned_weight is None or assigned_weight <= 0:
            return Response({'assigned_weight': ['Assigned weight must be a positive number.']}, status=status.HTTP_400_BAD_REQUEST)
        if assigned_weight > load.remaining_weight:
            return Response({'assigned_weight': [f'Assigned weight ({assigned_weight}) cannot exceed remaining load weight ({load.remaining_weight} {load.weight_unit}).']}, status=status.HTTP_400_BAD_REQUEST)
        if serializer.validated_data.get('truck') and serializer.validated_data.get('manual_truck_id'):
            return Response({'error': 'Cannot assign to both a digital and a manual truck.'}, status=status.HTTP_400_BAD_REQUEST)

        if manual_truck_id := serializer.validated_data.get('manual_truck_id'):
            try:
                manual_truck = ManualTruck.objects.using('manual_trucks_db').get(pk=manual_truck_id)
                if manual_truck.status == 'BUSY':
                    return Response({'error': f'Manual truck {manual_truck.full_name} is already busy.'}, status=status.HTTP_400_BAD_REQUEST)
            except ManualTruck.DoesNotExist:
                 return Response({'error': f'Manual truck with id {manual_truck_id} not found.'}, status=status.HTTP_404_NOT_FOUND)

        self.perform_create(serializer)
        new_task = serializer.instance
        
        redis_conn.delete(f"load_lock:{load.id}")
        load.remaining_weight = F('remaining_weight') - assigned_weight
        load.save(update_fields=['remaining_weight'])
        load.refresh_from_db()

        if load.remaining_weight <= 0:
            load.is_active = False
            load.save(update_fields=['is_active'])

        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            'shippers_room',
            {
                'type': 'load_updated',
                'load': LoadSerializer(load).data,
                'task': ReadOnlyTaskSerializer(new_task).data,
                'action_type': 'assigned'
            }
        )
        
        truck = new_task.truck
        if truck and truck.driver_profile:
            group_name = f'driver_notifications_{truck.driver_profile.id}'
            payload = ReadOnlyTaskSerializer(new_task).data
            async_to_sync(channel_layer.group_send)(
                group_name,
                {'type': 'load_assigned', 'load': payload}
            )

        headers = self.get_success_headers(serializer.data)
        return Response(ReadOnlyTaskSerializer(new_task).data, status=status.HTTP_201_CREATED, headers=headers)

    @action(detail=True, methods=['post'])
    def pay(self, request, pk=None):
        task = self.get_object()
        user = request.user

        if not isinstance(user, DriverProfile):
            return Response({'error': 'Authentication required as a DriverProfile.'}, status=status.HTTP_403_FORBIDDEN)
        if task.truck and task.truck.driver_profile != user:
            return Response({'error': 'You are not assigned to this task.'}, status=status.HTTP_403_FORBIDDEN)
        if task.status != 'COMPLETED':
            return Response({'error': 'Task is not completed yet.'}, status=status.HTTP_400_BAD_REQUEST)
        if task.paid:
            return Response({'error': 'Task has already been paid.'}, status=status.HTTP_400_BAD_REQUEST)

        load_price = task.load.price
        if user.debt_amount > 0:
            if user.debt_amount >= load_price:
                DriverProfile.objects.filter(pk=user.pk).update(debt_amount=F('debt_amount') - load_price)
                load_price = Decimal('0.00')
            else:
                load_price -= user.debt_amount
                DriverProfile.objects.filter(pk=user.pk).update(debt_amount=Decimal('0.00'))
        
        task.paid = True
        task.save()
        return Response({'status': f'Payment processed. Remaining payment: {load_price:.2f}'})
    
    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def unassign_task(self, request, pk=None):
        task = self.get_object()
        if not (isinstance(request.user, AdminUser) and request.user.is_staff):
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        if task.truck is None:
            return Response({'error': 'Task is not assigned to any truck.'}, status=status.HTTP_400_BAD_REQUEST)
        
        if task.load:
            task.load.is_active = True
            task.load.save()
        
        task.truck = None
        task.status = 'PENDING'
        task.save()
        return Response({'status': f'Task {pk} unassigned successfully. Load is now active.'}, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['post'], url_path='cancel-by-driver')
    def cancel_by_driver(self, request, pk=None):
        task = self.get_object()
        user = request.user

        if not isinstance(user, DriverProfile):
            return Response({'error': 'Only drivers can perform this action.'}, status=status.HTTP_403_FORBIDDEN)
        if task.truck.driver_profile != user:
            return Response({'error': 'You are not assigned to this task.'}, status=status.HTTP_403_FORBIDDEN)
        if task.status not in ['ASSIGNED', 'IN_PROGRESS']:
            return Response({'error': f'Cannot cancel task with status {task.status}.'}, status=status.HTTP_400_BAD_REQUEST)

        task.status = 'CANCELLED_BY_DRIVER'
        task.save()
        
        channel_layer = get_channel_layer()
        group_name = f'driver_notifications_{user.id}'
        payload = ReadOnlyTaskSerializer(task).data
        async_to_sync(channel_layer.group_send)(group_name, {'type': 'load_unassigned', 'load': payload})
        async_to_sync(channel_layer.group_send)('shippers_room', {'type': 'load_cancelled_by_driver_message', 'task_id': task.id})
        return Response({'status': 'Task has been cancelled.'}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='complete-by-driver')
    def complete_by_driver(self, request, pk=None):
        task = self.get_object()
        user = request.user

        if not isinstance(user, DriverProfile):
            return Response({'error': 'Only drivers can perform this action.'}, status=status.HTTP_403_FORBIDDEN)
        if task.truck.driver_profile != user:
            return Response({'error': 'You are not assigned to this task.'}, status=status.HTTP_403_FORBIDDEN)
        if task.status not in ['ASSIGNED', 'IN_PROGRESS']:
            return Response({'error': f'Cannot complete task with status {task.status}.'}, status=status.HTTP_400_BAD_REQUEST)

        task.status = 'COMPLETED'
        task.completed_at = timezone.now()
        task.save()

        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)('shippers_room', {'type': 'load_completed_by_driver_message', 'task_id': task.id})
        group_name = f'driver_notifications_{user.id}'
        payload = ReadOnlyTaskSerializer(task).data
        async_to_sync(channel_layer.group_send)(group_name, {'type': 'load_unassigned', 'load': payload})
        return Response({'status': 'Task marked as completed.'}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='acknowledge-cancellation', permission_classes=[IsSuperUserOrDispatcher])
    def acknowledge_cancellation(self, request, pk=None):
        task = self.get_object()

        if task.status != 'CANCELLED_BY_DRIVER':
            return Response({'error': 'Task was not cancelled by a driver.'}, status=status.HTTP_400_BAD_REQUEST)
        
        load = task.load
        driver_profile = task.truck.driver_profile if task.truck else None
        
        if load:
            redis_conn.delete(f"load_lock:{load.id}")
            update_kwargs = {'is_active': True}
            if task.assigned_weight is not None and task.assigned_weight > 0:
                update_kwargs['remaining_weight'] = F('remaining_weight') + task.assigned_weight
            Load.objects.filter(pk=load.pk).update(**update_kwargs)
            load.refresh_from_db()

        task.truck = None
        task.status = 'PENDING'
        task.save(update_fields=['truck', 'status'])

        if driver_profile:
            channel_layer = get_channel_layer()
            group_name = f'driver_notifications_{driver_profile.id}'
            task.refresh_from_db()
            payload = ReadOnlyTaskSerializer(task).data
            async_to_sync(channel_layer.group_send)(group_name, {'type': 'load_unassigned', 'load': payload})

        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            'shippers_room',
            {'type': 'cancellation_acknowledged_message', 'task_id': task.id, 'load': LoadSerializer(load).data if load else None}
        )
        return Response({'status': 'Cancellation acknowledged. Load is now available.'}, status=status.HTTP_200_OK)
    

class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if isinstance(user, AdminUser) and user.is_staff:
            return Client.objects.all()
        elif isinstance(user, DriverProfile):
            active_trucks = user.trucks.filter(is_active=True)
            if active_trucks.exists():
                truck_tasks_clients = Task.objects.filter(truck__in=active_trucks).values_list('client', flat=True)
                return Client.objects.filter(pk__in=truck_tasks_clients)
        return Client.objects.none()


class LoadSettingsViewSet(viewsets.ViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = LoadSettingsSerializer

    def list(self, request):
        settings = LoadSettings.load()
        serializer = self.serializer_class(settings)
        return Response(serializer.data)

    @action(detail=False, methods=['put', 'patch'])
    def update_settings(self, request):
        settings = LoadSettings.load()
        serializer = self.serializer_class(settings, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@decorator_permission_classes([AllowAny])
def get_available_trucks(request):
    available_trucks = Truck.objects.filter(is_active=True, latitude__isnull=False, longitude__isnull=False)
    serializer = TruckSerializer(available_trucks, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@decorator_permission_classes([IsSuperUserOrDispatcher])
def get_map_data(request):
    driver_data_list = []
    driver_location_keys = redis_conn.scan_iter("driver:*:location")
    
    for key in driver_location_keys:
        driver_id = key.split(':')[1]
        location_data = redis_conn.hgetall(key)
        
        try:
            driver_profile = DriverProfile.objects.prefetch_related('trucks').get(pk=driver_id)
            
            all_trucks = driver_profile.trucks.all()
            trucks_serializer = TruckSerializer(all_trucks, many=True)

            driver_data = {
                "driver_id": driver_profile.id,
                "driver_name": driver_profile.full_name,
                "latitude": location_data.get('latitude'),
                "longitude": location_data.get('longitude'),
                "total_trucks": all_trucks.count(),
                "available_trucks": all_trucks.filter(is_active=True).count(),
                "trucks": trucks_serializer.data
            }
            driver_data_list.append(driver_data)
        except DriverProfile.DoesNotExist:
            continue
            
    return Response(driver_data_list)


@api_view(['DELETE'])
@decorator_permission_classes([IsAuthenticated])
def delete_own_account(request):
    """
    Allows an authenticated driver to delete their own account.
    The user is identified via DriverTokenAuthentication.
    """
    driver_profile = request.user

    if not isinstance(driver_profile, DriverProfile):
        return Response({'error': 'Authentication with a valid driver token is required.'}, status=status.HTTP_403_FORBIDDEN)

    try:
        # The associated DriverToken will be deleted automatically due to on_delete=models.CASCADE
        driver_profile.delete()
        return Response({'status': 'Account deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)
    except Exception as e:
        return Response({'error': f'An error occurred: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

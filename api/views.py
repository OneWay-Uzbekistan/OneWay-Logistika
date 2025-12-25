from decimal import Decimal
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes as decorator_permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.utils import timezone
from django.conf import settings
from django.db.models import F # Import F object for atomic updates
from main.models import AdminUser, DriverProfile, Truck, Load, Task, Client, DriverToken # Updated imports
from .serializers import DriverProfileSerializer, TruckSerializer, LoadSerializer, TaskSerializer, ClientSerializer # Updated imports
from .authentication import DriverTokenAuthentication # Import custom authentication


@api_view(['POST'])
@decorator_permission_classes([AllowAny]) # Allow any for initial driver registration/login
def get_or_create_driver(request):
    """
    Custom view to get or create a DriverProfile and return a DriverToken.
    Accepts 'phone_number', 'full_name', 'cargo_type_preference', 'conditions' fields.
    Requires a valid API_SECRET_KEY in the 'X-API-KEY' header.
    """
    # Check for API secret key
    api_key = request.headers.get('X-API-KEY')
    if not api_key or api_key != settings.API_SECRET_KEY:
        return Response({'error': 'Unauthorized'}, status=status.HTTP_401_UNAUTHORIZED)

    phone_number = request.data.get('phone_number')
    full_name = request.data.get('full_name')
    cargo_type_preference = request.data.get('cargo_type_preference')
    conditions = request.data.get('conditions') # New field

    if not phone_number or not full_name:
        return Response({'error': 'Phone number and full name are required.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        driver_profile, created = DriverProfile.objects.get_or_create(
            phone_number=phone_number,
            defaults={
                'full_name': full_name,
                'cargo_type_preference': cargo_type_preference,
                'conditions': conditions
            }
        )
        # Always get or create a DriverToken for the DriverProfile
        driver_token, _ = DriverToken.objects.get_or_create(driver_profile=driver_profile)

        return Response({'token': driver_token.key, 'driver_profile_id': driver_profile.id}, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DriverProfileViewSet(viewsets.ModelViewSet):
    queryset = DriverProfile.objects.all()
    serializer_class = DriverProfileSerializer
    permission_classes = [IsAuthenticated] # Requires authentication by DriverTokenAuthentication

    def get_queryset(self):
        # If the user is an AdminUser and is staff, they can see all driver profiles.
        if isinstance(self.request.user, AdminUser) and self.request.user.is_staff:
            return DriverProfile.objects.all()
        # Drivers should not be able to list all profiles. They should use the detail view to see their own profile.
        elif isinstance(self.request.user, DriverProfile):
            return DriverProfile.objects.none()
        return DriverProfile.objects.none()

    @action(detail=False, methods=['post'], url_path='update-status')
    def update_status(self, request):
        # The authenticated user is now directly a DriverProfile instance
        if not isinstance(request.user, DriverProfile):
            return Response({'error': 'Authentication required as a DriverProfile.'}, status=status.HTTP_403_FORBIDDEN)

        driver_profile = request.user
        status_value = request.data.get('status')

        if status_value is None:
            return Response({'error': 'Status is required.'}, status=status.HTTP_400_BAD_REQUEST)

        valid_statuses = [choice[0] for choice in DriverProfile.DRIVER_STATUS_CHOICES]
        if status_value not in valid_statuses:
            return Response({'error': f'Invalid status. Must be one of {valid_statuses}'}, status=status.HTTP_400_BAD_REQUEST)

        driver_profile.status = status_value
        driver_profile.save()

        return Response({'status': f'Driver status updated to {status_value}.'}, status=status.HTTP_200_OK)


class TruckViewSet(viewsets.ModelViewSet):
    queryset = Truck.objects.all()
    serializer_class = TruckSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'], url_path='update-location')
    def update_location(self, request):
        if not isinstance(request.user, DriverProfile):
            return Response({'error': 'Authentication required as a DriverProfile.'}, status=status.HTTP_403_FORBIDDEN)

        driver_profile = request.user
        try:
            truck = driver_profile.trucks.get(is_active=True)
        except Truck.DoesNotExist:
            return Response({'error': 'Active truck not found for this driver profile.'}, status=status.HTTP_400_BAD_REQUEST)

        latitude = request.data.get('latitude')
        longitude = request.data.get('longitude')

        if latitude is None or longitude is None:
            return Response({'error': 'Latitude and longitude are required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            truck.latitude = Decimal(str(latitude))
            truck.longitude = Decimal(str(longitude))
            truck.last_location_update = timezone.now()
            truck.save()
            return Response({'status': 'Location updated successfully.'}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': f'Invalid data or server error: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)

    def get_queryset(self):
        if isinstance(self.request.user, AdminUser) and self.request.user.is_staff:
            return Truck.objects.all()
        elif isinstance(self.request.user, DriverProfile):
            return Truck.objects.filter(driver_profile=self.request.user, is_active=True)
        return Truck.objects.none()
    
class LoadViewSet(viewsets.ModelViewSet):
    queryset = Load.objects.all()
    serializer_class = LoadSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if isinstance(self.request.user, AdminUser) and self.request.user.is_staff:
            return Load.objects.all()
        elif isinstance(self.request.user, DriverProfile):
            try:
                # Get the active truck for the driver profile
                active_truck = self.request.user.trucks.get(is_active=True)
                # Get tasks assigned to this active truck
                truck_tasks = Task.objects.filter(truck=active_truck).values_list('load', flat=True)
                return Load.objects.filter(pk__in=truck_tasks)
            except Truck.DoesNotExist:
                pass
        return Load.objects.none()
    
class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if isinstance(self.request.user, AdminUser) and self.request.user.is_staff:
            return Task.objects.all()
        elif isinstance(self.request.user, DriverProfile):
            try:
                active_truck = self.request.user.trucks.get(is_active=True)
                return Task.objects.filter(truck=active_truck)
            except Truck.DoesNotExist:
                pass
        return Task.objects.none()

    @action(detail=True, methods=['post'])
    def pay(self, request, pk=None):
        task = self.get_object()

        if not isinstance(request.user, DriverProfile):
            return Response({'error': 'Authentication required as a DriverProfile.'}, status=status.HTTP_403_FORBIDDEN)

        # Ensure only the driver assigned to the task's truck can pay it
        if task.truck and task.truck.driver_profile != request.user:
            return Response({'error': 'You are not assigned to this task.'}, status=status.HTTP_403_FORBIDDEN)
        
        driver_profile = request.user
        
        if task.status != 'COMPLETED':
            return Response({'error': 'Task is not completed yet.'}, status=status.HTTP_400_BAD_REQUEST)
        if task.paid:
            return Response({'error': 'Task has already been paid.'}, status=status.HTTP_400_BAD_REQUEST)

        load_price = task.load.price
        
        # Use F() expressions for atomic updates to prevent race conditions
        if driver_profile.debt_amount > 0:
            if driver_profile.debt_amount >= load_price:
                DriverProfile.objects.filter(pk=driver_profile.pk).update(debt_amount=F('debt_amount') - load_price)
                load_price = Decimal('0.00')
            else:
                load_price -= driver_profile.debt_amount
                DriverProfile.objects.filter(pk=driver_profile.pk).update(debt_amount=Decimal('0.00'))
        
        task.paid = True
        task.save()
        
        return Response({'status': f'Payment processed. Remaining payment: {load_price:.2f}'})
    
class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if isinstance(self.request.user, AdminUser) and self.request.user.is_staff:
            return Client.objects.all()
        elif isinstance(self.request.user, DriverProfile):
            try:
                active_truck = self.request.user.trucks.get(is_active=True)
                truck_tasks_clients = Task.objects.filter(truck=active_truck).values_list('client', flat=True)
                return Client.objects.filter(pk__in=truck_tasks_clients)
            except Truck.DoesNotExist:
                pass
        return Client.objects.none()

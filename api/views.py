from decimal import Decimal
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes as decorator_permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authtoken.models import Token
from django.utils import timezone
from django.conf import settings
from main.models import Driver, Truck, Load, Task, Client
from .serializers import DriverSerializer, TruckSerializer, LoadSerializer, TaskSerializer, ClientSerializer


@api_view(['POST'])
@decorator_permission_classes([AllowAny])
def get_or_create_driver(request):
    """
    Custom view to get or create a driver and return an auth token.
    Accepts 'number' and 'name' fields.
    Requires API_SECRET_KEY in Authorization header.
    """
    api_key = request.headers.get('Authorization')
    if not api_key or api_key != settings.API_SECRET_KEY:
        return Response({'error': 'Unauthorized'}, status=status.HTTP_401_UNAUTHORIZED)

    number = request.data.get('number')
    name = request.data.get('name')
    if not number or not name:
        return Response({'error': 'Phone number and name are required.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        # Defaults are only used when creating a new object.
        defaults = {'name': name}
        driver, created = Driver.objects.get_or_create(number=number, defaults=defaults)

        if created:
            # If a new driver is created, set an unusable password.
            driver.set_unusable_password()
            driver.save()

        token, _ = Token.objects.get_or_create(user=driver)
        return Response({'token': token.key}, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DriverViewSet(viewsets.ModelViewSet):
    queryset = Driver.objects.all()
    serializer_class = DriverSerializer
    
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # A driver can only see and edit their own profile
        return Driver.objects.filter(pk=self.request.user.pk)

    @action(detail=False, methods=['post'], url_path='update-status')
    def update_status(self, request):
        driver = request.user # The authenticated user is the driver
        status_value = request.data.get('status')

        if status_value is None:
            return Response({'error': 'Status is required.'}, status=status.HTTP_400_BAD_REQUEST)

        # Validate status_value against DRIVER_STATUS_CHOICES
        valid_statuses = [choice[0] for choice in Driver.DRIVER_STATUS_CHOICES]
        if status_value not in valid_statuses:
            return Response({'error': f'Invalid status. Must be one of {valid_statuses}'}, status=status.HTTP_400_BAD_REQUEST)

        driver.status = status_value
        driver.save()

        return Response({'status': f'Driver status updated to {status_value}.'}, status=status.HTTP_200_OK)
    
class TruckViewSet(viewsets.ModelViewSet):
    queryset = Truck.objects.all()
    serializer_class = TruckSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'], url_path='update-location')
    def update_location(self, request):
        # A driver can only update the location of their assigned truck
        if not hasattr(request.user, 'truck') or not request.user.truck:
            return Response({'error': 'Driver not associated with a truck.'}, status=status.HTTP_400_BAD_REQUEST)

        truck = request.user.truck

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
        # A driver can only see the truck associated with their profile
        if self.request.user.is_authenticated and hasattr(self.request.user, 'truck'):
            return Truck.objects.filter(pk=self.request.user.truck.pk)
        return Truck.objects.none()
    
class LoadViewSet(viewsets.ModelViewSet):
    queryset = Load.objects.all()
    serializer_class = LoadSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # A driver should see loads associated with their assigned tasks
        if self.request.user.is_authenticated:
            driver_tasks = Task.objects.filter(driver=self.request.user).values_list('load', flat=True)
            return Load.objects.filter(pk__in=driver_tasks)
        return Load.objects.none()
    
class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # A driver can only see tasks assigned to them
        if self.action == 'pay':
            return Task.objects.all()
        if self.request.user.is_authenticated:
            return Task.objects.filter(driver=self.request.user)
        return Task.objects.none()

    @action(detail=True, methods=['post'])
    def pay(self, request, pk=None):
        task = self.get_object()
        if task.driver != request.user:
            return Response({'error': 'You are not assigned to this task.'}, status=status.HTTP_403_FORBIDDEN)
        driver = task.driver
        if task.status != 'COMPLETED':
            return Response({'error': 'Task is not completed yet.'}, status=status.HTTP_400_BAD_REQUEST)
        if task.paid:
            return Response({'error': 'Task has already been paid.'}, status=status.HTTP_400_BAD_REQUEST)

        load_price = task.load.price
        if driver.debt_amount > 0:
            if driver.debt_amount >= load_price:
                driver.debt_amount -= load_price
                load_price = Decimal('0.00')
            else:
                load_price -= driver.debt_amount
                driver.debt_amount = Decimal('0.00')
        
        driver.save()
        task.paid = True
        task.save()
        
        return Response({'status': f'Payment processed. Remaining payment: {load_price:.2f}'})
    
class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # A driver should only see clients associated with their assigned tasks
        if self.request.user.is_authenticated:
            driver_tasks_clients = Task.objects.filter(driver=self.request.user).values_list('client', flat=True)
            return Client.objects.filter(pk__in=driver_tasks_clients)
        return Client.objects.none()

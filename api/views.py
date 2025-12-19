from decimal import Decimal
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from main.models import Driver, Truck, Load, Task, Client
from .serializers import DriverSerializer, TruckSerializer, LoadSerializer, TaskSerializer, ClientSerializer

class DriverViewSet(viewsets.ModelViewSet):
    queryset = Driver.objects.all()
    serializer_class = DriverSerializer
    
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # A driver can only see and edit their own profile
        return Driver.objects.filter(pk=self.request.user.pk)
    
class TruckViewSet(viewsets.ModelViewSet):
    queryset = Truck.objects.all()
    serializer_class = TruckSerializer
    permission_classes = [IsAuthenticated]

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

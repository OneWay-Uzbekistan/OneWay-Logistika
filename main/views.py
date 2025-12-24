from django.shortcuts import render
from django.db import models
from .models import Driver, Truck, Load, Task, Client

def dashboard(request):
    drivers = Driver.objects.all()
    trucks = Truck.objects.all()
    loads = Load.objects.all()
    tasks = Task.objects.all()
    clients = Client.objects.all()
    recent_tasks = Task.objects.order_by('-date')[:5]
    top_drivers = Driver.objects.order_by('?')[:3] # Get 3 random drivers for now

    total_trucks = trucks.count()
    available_trucks = Driver.objects.filter(status='AVAILABLE').count()
    total_revenue = Task.objects.filter(status='COMPLETED').aggregate(total_revenue=models.Sum('load__price'))['total_revenue'] or 0
    blocked_drivers = drivers.filter(is_blocked=True).count()

    trucks_for_map = list(trucks.values('id', 'license_plate', 'latitude', 'longitude', 'vehicle_type', 'driver__name', 'driver__status'))

    context = {
        'drivers': drivers,
        'trucks': trucks,
        'loads': loads,
        'tasks': tasks,
        'clients': clients,
        'total_trucks': total_trucks,
        'available_trucks': available_trucks,
        'total_revenue': total_revenue,
        'blocked_drivers': blocked_drivers,
        'recent_tasks': recent_tasks,
        'top_drivers': top_drivers,
        'trucks_for_map': trucks_for_map,
    }
    return render(request, 'index.html', context)

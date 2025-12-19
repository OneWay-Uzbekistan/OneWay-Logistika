from django.contrib import admin
from .models import Driver, Truck, Load, Task, Client

class DriverAdmin(admin.ModelAdmin):
    list_display = ('name', 'number', 'is_blocked', 'debt_amount', 'status')
    list_filter = ('status', 'is_blocked')

class TaskAdmin(admin.ModelAdmin):
    list_display = ('driver', 'client', 'load', 'date', 'status', 'paid')
    list_filter = ('status', 'date')

class LoadAdmin(admin.ModelAdmin):
    list_display = ('name', 'client', 'price', 'weight', 'required_vehicle')
    search_fields = ('name', 'client__name')

class ClientAdmin(admin.ModelAdmin):
    list_display = ('name', 'number')
    search_fields = ('name',)

class TruckAdmin(admin.ModelAdmin):
    list_display = ('vehicle_type', 'latitude', 'longitude', 'is_active')
    list_filter = ('is_active', 'vehicle_type')

admin.site.register(Driver, DriverAdmin)
admin.site.register(Truck, TruckAdmin)
admin.site.register(Load, LoadAdmin)
admin.site.register(Task, TaskAdmin)
admin.site.register(Client, ClientAdmin)

from django.contrib import admin
from .models import AdminUser, DriverProfile, Truck, Load, Task, Client

class AdminUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'full_name', 'is_staff', 'is_superuser', 'is_active', 'profile_picture')
    list_filter = ('is_staff', 'is_superuser', 'is_active')
    search_fields = ('username', 'email', 'full_name')
    fields = ('username', 'email', 'full_name', 'profile_picture', 'is_staff', 'is_superuser', 'is_active', 'last_login', 'date_joined', 'groups', 'user_permissions')

class TaskAdmin(admin.ModelAdmin):
    list_display = ('truck', 'client', 'load', 'date', 'status', 'paid')
    list_filter = ('status', 'date', 'truck__driver_profile')
    search_fields = ('truck__license_plate', 'client__name', 'load__name')

class LoadAdmin(admin.ModelAdmin):
    list_display = ('name', 'client', 'price', 'weight_description', 'total_weight', 'remaining_weight', 'weight_unit', 'required_vehicle')
    search_fields = ('name', 'client__name')

class ClientAdmin(admin.ModelAdmin):
    list_display = ('name', 'number')
    search_fields = ('name',)

class DriverProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone_number', 'status', 'is_blocked', 'debt_amount')
    list_filter = ('status', 'is_blocked')
    search_fields = ('full_name', 'phone_number')

class TruckAdmin(admin.ModelAdmin):
    list_display = ('driver_profile', 'license_plate', 'vehicle_type', 'latitude', 'longitude', 'is_active')
    list_filter = ('is_active', 'vehicle_type', 'driver_profile')
    search_fields = ('license_plate', 'driver_profile__full_name')

admin.site.register(AdminUser, AdminUserAdmin)
admin.site.register(DriverProfile, DriverProfileAdmin)
admin.site.register(Truck, TruckAdmin)
admin.site.register(Load, LoadAdmin)
admin.site.register(Task, TaskAdmin)
admin.site.register(Client, ClientAdmin)

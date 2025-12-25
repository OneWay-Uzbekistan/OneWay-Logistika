from rest_framework import serializers
from main.models import DriverProfile, Truck, Load, Task, Client # Updated imports

class DriverProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = DriverProfile
        fields = ['id', 'full_name', 'phone_number', 'cargo_type_preference', 'is_blocked', 'block_reason', 'debt_amount', 'status']

class TruckSerializer(serializers.ModelSerializer):
    driver_profile = serializers.PrimaryKeyRelatedField(queryset=DriverProfile.objects.all(), allow_null=True, required=False) # Add driver_profile field

    class Meta:
        model = Truck
        fields = ['id', 'driver_profile', 'license_plate', 'vehicle_type', 'latitude', 'longitude', 'is_active']
        read_only_fields = ['license_plate'] # License plate is set once, not updated via this serializer directly

class LoadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Load
        fields = ['id', 'name', 'client', 'is_active', 'price', 'adress_from', 'adress_to', 'weight', 'required_vehicle']

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'truck', 'client', 'load', 'date', 'status', 'paid']
        read_only_fields = ['truck', 'client', 'load'] # truck is set by internal logic, not API
        
class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ['id', 'name', 'number']

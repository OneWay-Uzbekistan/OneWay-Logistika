from rest_framework import serializers
from main.models import DriverProfile, Truck, ManualTruck, Load, Task, Client, LoadSettings # Updated imports
from decimal import Decimal
import re

class CleanDecimalField(serializers.DecimalField):
    """
    A DecimalField that cleans the input by stripping non-digit characters
    (except decimal point and leading minus sign) before validation.
    This allows for more flexible input from the frontend, e.g., "5 000 000 so'm"
    """
    def to_internal_value(self, data):
        if isinstance(data, str):
            # Remove all non-digit characters, but keep the decimal point and leading minus sign
            cleaned_data = re.sub(r'[^\d.-]', '', data)
            # Ensure only one decimal point
            if cleaned_data.count('.') > 1:
                parts = cleaned_data.split('.')
                cleaned_data = parts[0] + '.' + ''.join(parts[1:])
            # Handle multiple minus signs (keep only first if at beginning)
            if cleaned_data.count('-') > 1:
                if cleaned_data.startswith('-'):
                    cleaned_data = '-' + re.sub(r'-', '', cleaned_data[1:])
                else:
                    cleaned_data = re.sub(r'-', '', cleaned_data)

            # If after cleaning, it's an empty string, treat as None or 0 as appropriate for field
            if not cleaned_data:
                return super().to_internal_value(None) # Let parent handle if it allows null or default
            
            try:
                # Attempt conversion to Decimal to handle leading zeros correctly
                data = Decimal(cleaned_data)
            except Exception:
                # If conversion fails, let the parent validator handle it as an invalid number
                pass
        return super().to_internal_value(data)


class DriverProfileSerializer(serializers.ModelSerializer):
    api_key = serializers.SerializerMethodField()

    class Meta:
        model = DriverProfile
        fields = ['id', 'full_name', 'phone_number', 'cargo_type_preference', 'is_blocked', 'block_reason', 'debt_amount', 'status', 'latitude', 'longitude', 'api_key']

    def get_api_key(self, obj):
        from django.conf import settings
        return settings.API_SECRET_KEY

class TruckSerializer(serializers.ModelSerializer):
    driver_profile_full_name = serializers.CharField(source='driver_profile.full_name', read_only=True)
    driver_profile_phone_number = serializers.CharField(source='driver_profile.phone_number', read_only=True)
    driver_profile_is_blocked = serializers.BooleanField(source='driver_profile.is_blocked', read_only=True)

    class Meta:
        model = Truck
        fields = ['id', 'driver_profile', 'driver_profile_full_name', 'driver_profile_phone_number', 'driver_profile_is_blocked', 'license_plate', 'vehicle_type', 'capacity', 'conditions', 'latitude', 'longitude', 'is_active']
        read_only_fields = ['latitude', 'longitude'] # These are updated via specific actions, not direct serializer update

class ManualTruckSerializer(serializers.ModelSerializer):
    class Meta:
        model = ManualTruck
        fields = ['id', 'full_name', 'phone_number', 'address', 'truck_type', 'capacity', 'conditions', 'status']

class LoadSerializer(serializers.ModelSerializer):
    price = CleanDecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True) # Explicitly define and use CleanDecimalField

    class Meta:
        model = Load
        fields = ['id', 'name', 'client', 'is_active', 'price', 'adress_from', 'adress_to', 
                  'weight_description', 'total_weight', 'remaining_weight', 'weight_unit', 'required_vehicle']

class TaskSerializer(serializers.ModelSerializer):
    price = CleanDecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True) # Use CleanDecimalField
    company_share = CleanDecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True) # Use CleanDecimalField

    class Meta:
        model = Task
        fields = ['id', 'truck', 'manual_truck_id', 'is_manual', 'client', 'load', 'date', 'status', 'paid', 
                  'price', 'company_share', 'assigned_weight', 'weight_unit'] # Added assigned_weight and weight_unit

class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ['id', 'name', 'number']

class LoadSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoadSettings
        fields = ['expiration_time_seconds']

class ReadOnlyTaskSerializer(serializers.ModelSerializer):
    truck = TruckSerializer(read_only=True)
    load = LoadSerializer(read_only=True)
    client = ClientSerializer(read_only=True)

    class Meta:
        model = Task
        fields = ['id', 'truck', 'manual_truck_id', 'is_manual', 'client', 'load', 'date', 'status', 'paid', 
                  'price', 'company_share', 'assigned_weight', 'weight_unit'] # Added assigned_weight and weight_unit
        
# New serializer for WebSocket notifications to drivers
class AssignedTaskSerializer(serializers.ModelSerializer):
    """
    Read-only serializer for sending a detailed package of information
    about an assigned task to a driver via WebSocket.
    """
    load_name = serializers.CharField(source='load.name', read_only=True)
    route = serializers.SerializerMethodField()
    # Updated to use new weight fields
    weight_description = serializers.CharField(source='load.weight_description', read_only=True)
    total_weight = serializers.DecimalField(source='load.total_weight', max_digits=10, decimal_places=2, read_only=True)
    remaining_weight = serializers.DecimalField(source='load.remaining_weight', max_digits=10, decimal_places=2, read_only=True)
    weight_unit = serializers.CharField(source='load.weight_unit', read_only=True)

    assigned_weight = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    price = serializers.DecimalField(source='load.price', max_digits=10, decimal_places=2, read_only=True)

    client_name = serializers.CharField(source='client.name', read_only=True)
    client_phone = serializers.CharField(source='client.number', read_only=True)

    driver_name = serializers.CharField(source='truck.driver_profile.full_name', read_only=True)
    driver_phone = serializers.CharField(source='truck.driver_profile.phone_number', read_only=True)

    truck_model = serializers.CharField(source='truck.vehicle_type', read_only=True)
    license_plate = serializers.CharField(source='truck.license_plate', read_only=True)

    class Meta:
        model = Task
        fields = [
            'id',
            'load_name',
            'route',
            'weight_description', 'total_weight', 'remaining_weight', 'weight_unit', # New weight fields
            'assigned_weight', # New assigned weight
            'price',
            'client_name',
            'client_phone',
            'driver_name',
            'driver_phone',
            'truck_model',
            'license_plate',
            'status',
        ]

    def get_route(self, obj):
        # Combine address_from and address_to into a single route string
        return f"{obj.load.adress_from} → {obj.load.adress_to}"


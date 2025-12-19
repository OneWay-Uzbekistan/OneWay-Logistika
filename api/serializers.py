from rest_framework import serializers
from main.models import Driver, Truck, Load, Task, Client

class DriverSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True) # Add password field as write-only

    class Meta:
        model = Driver
        fields = ['id', 'name', 'number', 'truck', 'is_blocked', 'block_reason', 'debt_amount', 'password', 'status']

    def create(self, validated_data):
        # Override create to handle password hashing
        password = validated_data.pop('password', None)
        driver = Driver.objects.create(**validated_data)
        if password is not None:
            driver.set_password(password) # set_password handles hashing
            driver.save()
        return driver

class TruckSerializer(serializers.ModelSerializer):
    class Meta:
        model = Truck
        fields = ['id', 'vehicle_type', 'latitude', 'longitude', 'is_active']

class LoadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Load
        fields = ['id', 'name', 'client', 'is_active', 'price', 'adress_from', 'adress_to', 'weight', 'required_vehicle']

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'driver', 'client', 'load', 'date', 'status', 'paid']
        read_only_fields = ['driver', 'client', 'load']
        
class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ['id', 'name', 'number']

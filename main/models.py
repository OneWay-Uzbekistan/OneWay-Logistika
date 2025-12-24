from django.db import models
from django.contrib.auth.models import AbstractUser, UserManager # Import AbstractUser and UserManager
from django.conf import settings

class CustomDriverManager(UserManager):
    def create_user(self, number, name, password=None, **extra_fields):
        if not number:
            raise ValueError('The given number must be set')
        if not name:
            raise ValueError('The given name must be set')
        user = self.model(number=number, name=name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, number, name, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(number, name, password, **extra_fields)


class Driver(AbstractUser):
    DRIVER_STATUS_CHOICES = [
        ('AVAILABLE', 'Available'),
        ('ON_LOAD', 'On Load'),
        ('OFF_DUTY', 'Off Duty'),
        ('BREAK', 'Break'),
    ]
    username = None
    name = models.CharField(max_length=255)
    number = models.CharField(max_length=255, unique=True)
    is_blocked = models.BooleanField(default=False)
    block_reason = models.TextField(blank=True, null=True)
    debt_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(
        max_length=20,
        choices=DRIVER_STATUS_CHOICES,
        default=DRIVER_STATUS_CHOICES[0][0], # Default to off-duty until explicitly set
    )

    USERNAME_FIELD = 'number'
    REQUIRED_FIELDS = ['name']

    objects = CustomDriverManager()

    def __str__(self):
        return self.name

class Truck(models.Model):
    driver = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='truck_assigned'
    )
    license_plate = models.CharField(max_length=255, unique=True)
    vehicle_type = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True) # e.g., 999.999999
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True) # e.g., 999.999999
    is_active = models.BooleanField(default=False)
    last_location_update = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.license_plate

class Load(models.Model):
    name = models.CharField(max_length=255)
    client = models.ForeignKey("Client", on_delete=models.CASCADE, related_name='loads')
    is_active = models.BooleanField(default=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    adress_from = models.CharField(max_length=255)
    adress_to = models.CharField(max_length=255)
    weight = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    required_vehicle = models.CharField(max_length=255)

from django.conf import settings

class Task(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ASSIGNED', 'Assigned'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]
    driver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    client = models.ForeignKey("Client", on_delete=models.SET_NULL, null=True)
    load = models.ForeignKey(Load, on_delete=models.SET_NULL, null=True)
    date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_CHOICES[0][0],
    )
    paid = models.BooleanField(default=False)

class Client(models.Model):
    name = models.CharField(max_length=255)
    number = models.CharField(max_length=255)

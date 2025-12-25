from django.db import models
from django.contrib.auth.models import AbstractUser, UserManager
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class CustomUserManager(UserManager):
    def create_user(self, username, email, full_name, password=None, **extra_fields):
        if not username:
            raise ValueError(_('The Username field must be set'))
        if not email:
            raise ValueError(_('The Email field must be set'))
        if not full_name:
            raise ValueError(_('The Full Name field must be set'))
        email = self.normalize_email(email)
        user = self.model(username=username, email=email, full_name=full_name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, full_name, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))

        return self.create_user(username, email, full_name, password, **extra_fields)


class AdminUser(AbstractUser):
    full_name = models.CharField(_('full name'), max_length=255, blank=True)
    email = models.EmailField(_('email address'), unique=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email', 'full_name']

    objects = CustomUserManager()

    def __str__(self):
        return self.full_name


class DriverProfile(models.Model):
    DRIVER_STATUS_CHOICES = [
        ('AVAILABLE', 'Available'),
        ('ON_LOAD', 'On Load'),
        ('OFF_DUTY', 'Off Duty'),
        ('BREAK', 'Break'),
    ]

    phone_number = models.CharField(max_length=255, unique=-True)
    full_name = models.CharField(max_length=255)
    cargo_type_preference = models.TextField(blank=True, null=True)
    conditions = models.TextField(blank=True, null=True)  # New field for conditions

    is_blocked = models.BooleanField(default=False)
    block_reason = models.TextField(blank=True, null=True)
    debt_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(
        max_length=20,
        choices=DRIVER_STATUS_CHOICES,
        default=DRIVER_STATUS_CHOICES[0][0],
    )

    @property
    def is_authenticated(self):
        return True

    def __str__(self):
        return self.full_name


class Client(models.Model):


    name = models.CharField(max_length=255)


    number = models.CharField(max_length=255)








import os


import binascii





class DriverToken(models.Model):


    key = models.CharField(_("Key"), max_length=40, primary_key=True)


    driver_profile = models.OneToOneField(


        DriverProfile, related_name='auth_token', on_delete=models.CASCADE, verbose_name=_("Driver Profile")


    )


    created = models.DateTimeField(_("Created"), auto_now_add=True)





    class Meta:


        verbose_name = _("Driver Token")


        verbose_name_plural = _("Driver Tokens")





    def save(self, *args, **kwargs):


        if not self.key:


            self.key = self.generate_key()


        return super().save(*args, **kwargs)





    def generate_key(self):


        return binascii.hexlify(os.urandom(20)).decode()





    def __str__(self):


        return self.key








class Truck(models.Model):
    driver_profile = models.ForeignKey(
        DriverProfile,
        on_delete=models.CASCADE,
        related_name='trucks',
        null=True,
        blank=True
    )
    license_plate = models.CharField(max_length=255, unique=True)
    vehicle_type = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_active = models.BooleanField(default=False)
    last_location_update = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if self.is_active and self.driver_profile:
            self.__class__.objects.filter(
                driver_profile=self.driver_profile,
            ).exclude(pk=self.pk).update(is_active=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.license_plate


class Load(models.Model):
    name = models.CharField(max_length=255)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='loads')
    is_active = models.BooleanField(default=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    adress_from = models.CharField(max_length=255)
    adress_to = models.CharField(max_length=255)
    weight = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    required_vehicle = models.CharField(max_length=255)


class Task(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ASSIGNED', 'Assigned'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]
    truck = models.ForeignKey(Truck, on_delete=models.SET_NULL, null=True)
    client = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True)
    load = models.ForeignKey(Load, on_delete=models.SET_NULL, null=True)
    date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_CHOICES[0][0],
    )
    paid = models.BooleanField(default=False)

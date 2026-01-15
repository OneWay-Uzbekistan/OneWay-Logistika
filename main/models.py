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
    ROLE_CHOICES = (
        ('SUPERUSER', 'Superuser'),
        ('DISPATCHER', 'Dispatcher'),
        ('LOAD_FINDER', 'Load Finder'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='DISPATCHER')
    full_name = models.CharField(_('full name'), max_length=255, blank=True)
    email = models.EmailField(_('email address'), unique=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True) # Added phone number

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

    phone_number = models.CharField(max_length=255, unique=True) # Changed to unique=True for phone_number
    full_name = models.CharField(max_length=255)
    cargo_type_preference = models.TextField(blank=True, null=True)
    conditions = models.TextField(blank=True, null=True)  # New field for conditions

    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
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
    capacity = models.CharField(max_length=255, default='0', blank=True)
    conditions = models.TextField(blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_active = models.BooleanField(default=False)
    last_location_update = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

    def __str__(self):
        return self.license_plate


class ManualTruck(models.Model):
    STATUS_CHOICES = [
        ('AVAILABLE', 'Available'),
        ('BUSY', 'Busy'),
    ]
    full_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20)
    license_plate = models.CharField(max_length=255, blank=True, null=True) # Yangi maydon
    address = models.CharField(max_length=255, blank=True, null=True)
    truck_type = models.CharField(max_length=255)
    capacity = models.CharField(max_length=255, blank=True, null=True)
    conditions = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='AVAILABLE')

    def __str__(self):
        return f"{self.full_name} - {self.truck_type}"


class Load(models.Model):
    name = models.CharField(max_length=255)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='loads')
    is_active = models.BooleanField(default=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    adress_from = models.CharField(max_length=255)
    adress_to = models.CharField(max_length=255)
    
    # Weight fields for partial assignment
    weight_description = models.CharField(max_length=255, default='0', help_text="Textual description of weight, e.g., '10 tons, 30 m3'")
    total_weight = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, help_text="Total numeric weight of the load")
    remaining_weight = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, help_text="Remaining numeric weight of the load")
    weight_unit = models.CharField(max_length=20, default='tons', help_text="Unit of weight, e.g., 'tons', 'kg'")

    required_vehicle = models.CharField(max_length=255)
    expires_at = models.DateTimeField(null=True, blank=True, help_text=_("The load will be automatically deleted after this time."))

    def save(self, *args, **kwargs):
        # If it's a new load, set remaining_weight to total_weight
        if not self.pk:
            self.remaining_weight = self.total_weight
        super().save(*args, **kwargs)


# Module-level cache for CompanySettings
_company_settings_cache = None

def get_company_settings():
    """
    Efficiently retrieves the CompanySettings singleton, using a module-level cache
    to avoid hitting the database on every call.
    """
    global _company_settings_cache
    if _company_settings_cache is None:
        _company_settings_cache, created = CompanySettings.objects.get_or_create(pk=1)
    return _company_settings_cache

class Task(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ASSIGNED', 'Assigned'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
        ('CANCELLED_BY_DRIVER', 'Cancelled by Driver'),
        ('UNPAID', 'Unpaid'),
    ]
    # Fields for assignment
    truck = models.ForeignKey(Truck, on_delete=models.SET_NULL, null=True, blank=True) # For digital trucks
    manual_truck_id = models.IntegerField(null=True, blank=True) # For manual trucks
    is_manual = models.BooleanField(default=False) # To differentiate

    client = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True)
    load = models.ForeignKey(Load, on_delete=models.SET_NULL, null=True)
    date = models.DateField()
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)  # Overridden price for the task
    
    # Weight assigned to this specific task
    assigned_weight = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    weight_unit = models.CharField(max_length=20, null=True, blank=True)

    company_share = models.DecimalField(max_digits=10, decimal_places=2, default=0.00) # Company's share
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_CHOICES[1][0],
    )
    paid = models.BooleanField(default=False)
    dispatcher_paid = models.BooleanField(default=False) # Yangi maydon
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_tasks'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    @property
    def company_net_profit(self):
        from decimal import Decimal
        settings = get_company_settings()
        if settings:
            profit_percentage = settings.profit_percentage / 100
            return self.company_share * profit_percentage
        return Decimal('0.00')

    @property
    def dispatcher_share(self):
        from decimal import Decimal
        settings = get_company_settings()
        if settings:
            profit_percentage = settings.profit_percentage / 100
            return self.company_share * (1 - profit_percentage)
        return Decimal('0.00')

# Singleton model for company-wide settings
class CompanySettings(models.Model):
    name = models.CharField(max_length=255, default="Default Settings")
    # Company's percentage share from tasks
    profit_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=10.00, help_text="The percentage the company takes from a task's price.")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Company Settings"

class LoadSettings(models.Model):
    expiration_time_seconds = models.PositiveIntegerField(
        default=86400, # Default to 24 hours (24 * 60 * 60)
        help_text=_("The time in seconds after which a newly created load will automatically be deleted. Set to 0 to disable auto-deletion.")
    )

    def __str__(self):
        return "Load Settings"

    class Meta:
        verbose_name_plural = "Load Settings"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass # Prevent deletion

    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj

# Model to track salary payments to dispatchers
class SalaryPayment(models.Model):
    dispatcher = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'DISPATCHER'},
        related_name='salary_payments'
    )
    start_date = models.DateField()
    end_date = models.DateField()
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    paid_at = models.DateTimeField(auto_now_add=True)
    paid_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        limit_choices_to={'is_superuser': True},
        related_name='approved_salaries'
    )

    def __str__(self):
        return f"Salary for {self.dispatcher.full_name} from {self.start_date} to {self.end_date}"



# Singleton model for the landing page content
class LandingPageContent(models.Model):
    # Hero Section
    hero_title = models.CharField(max_length=200, default="Connecting Loads with Trucks. Instantly.")
    hero_subtitle = models.TextField(default="Our platform makes it easy for shippers to find reliable trucks and for drivers to find profitable loads, right from their current location.")
    hero_image = models.ImageField(upload_to='landing_page/', blank=True, null=True)

    # Shipper Section
    shippers_title = models.CharField(max_length=200, default="Yuk Beruvchilar Uchun")
    shippers_description = models.TextField(default="Stop wasting time with phone calls and endless searching. Post your load on our platform and instantly connect with a network of verified truck drivers ready to go. Our real-time GPS tracking gives you full visibility from pickup to delivery.")
    shippers_feature1 = models.CharField(max_length=100, default="Post loads in seconds")
    shippers_feature2 = models.CharField(max_length=100, default="Get competitive quotes")
    shippers_feature3 = models.CharField(max_length=100, default="Track your shipment in real-time")
    shippers_image = models.ImageField(upload_to='landing_page/', blank=True, null=True)

    SHIPPER_BUTTON_CHOICES = [
        ('WEB', 'Veb-sayt orqali'),
        ('TELEGRAM', 'Telegram bot orqali'),
        ('PHONE', 'Telefon orqali'),
    ]
    shipper_button_type = models.CharField(
        max_length=10,
        choices=SHIPPER_BUTTON_CHOICES,
        default='WEB',
        help_text="'Yuk Beruvchilar Uchun' bo'limidagi tugma turini tanlang"
    )
    shipper_button_telegram_url = models.URLField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Agar 'Telegram bot' tanlansa, bu yerga URLni kiriting"
    )
    shipper_button_phone_number = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text="Agar 'Telefon' tanlansa, bu yerga raqamni kiriting (+998...)"
    )

    # Driver Section
    drivers_title = models.CharField(max_length=200, default="Haydovchilar Uchun")
    drivers_description = models.TextField(default="Maximize your earnings with the Oneway driver app. Find profitable loads near you, reduce empty miles, and get paid faster. Our app is simple to use and built to keep you moving.")
    drivers_feature1 = models.CharField(max_length=100, default="Find loads based on your location")
    drivers_feature2 = models.CharField(max_length=100, default="Accept jobs with one tap")
    drivers_feature3 = models.CharField(max_length=100, default="Fast and reliable payments")
    drivers_image = models.ImageField(upload_to='landing_page/', blank=True, null=True)
    driver_button_apk_url = models.URLField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Android ilovasini yuklab olish uchun URL (.apk)"
    )
    
    # About Section
    about_title = models.CharField(max_length=200, default="We are Revolutionizing Road Freight")
    about_description = models.TextField(default="Oneway was founded with a simple mission: to make trucking more efficient for everyone. We saw that shippers struggled to find reliable trucks, and drivers wasted time and fuel on empty trips. By leveraging modern technology through our easy-to-use mobile app, we connect both sides of the market, creating value and opportunities for shippers and drivers alike.")

    # Contact Section
    contact_phone = models.CharField(max_length=20, blank=True, null=True, help_text="Enter phone number with country code, e.g., +998901234567")
    contact_telegram = models.CharField(max_length=100, blank=True, null=True, help_text="Enter Telegram username or link, e.g., @username or https://t.me/username")
    contact_instagram = models.CharField(max_length=100, blank=True, null=True, help_text="Enter Instagram profile URL")

    def __str__(self):
        return "Landing Page Content"

    # Enforce a single instance (singleton pattern)
    def save(self, *args, **kwargs):
        self.pk = 1
        super(LandingPageContent, self).save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass # Prevent deletion

    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj

    class Meta:
        verbose_name_plural = "Landing Page Content"


# Singleton model for Telegram Bot settings
class TelegramBotSettings(models.Model):
    bot_token = models.CharField(max_length=255, blank=True, null=True, help_text="Enter your Telegram Bot token from BotFather.")
    welcome_message = models.TextField(blank=True, null=True, help_text="The message the bot will send when a user starts it.")

    def __str__(self):
        return "Telegram Bot Settings"

    # Enforce a single instance (singleton pattern)
    def save(self, *args, **kwargs):
        self.pk = 1
        super(TelegramBotSettings, self).save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass # Prevent deletion

    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj

    class Meta:
        verbose_name_plural = "Telegram Bot Settings"

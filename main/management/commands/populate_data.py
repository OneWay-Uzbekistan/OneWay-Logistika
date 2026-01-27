import random
import datetime # NEW IMPORT
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone as django_timezone # ALIASED IMPORT
from faker import Faker
from main.models import AdminUser, DriverProfile, Truck, Client, Load, Task

class Command(BaseCommand):
    help = 'Populates the database with fake data for development and testing.'

    def add_arguments(self, parser):
        parser.add_argument('--num_admin_users', type=int, default=5, help='Number of fake admin users to create.')
        parser.add_argument('--num_drivers', type=int, default=20, help='Number of fake driver profiles to create.')
        parser.add_argument('--num_clients', type=int, default=10, help='Number of fake clients to create.')
        parser.add_argument('--num_trucks_per_driver', type=int, default=1, help='Number of fake trucks per driver.')
        parser.add_argument('--num_loads_per_client', type=int, default=5, help='Number of fake loads per client.')
        parser.add_argument('--num_tasks', type=int, default=50, help='Number of fake tasks to create.')

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Deleting all existing data...'))
        AdminUser.objects.all().exclude(username='zero').delete() # Keep the 'zero' user
        DriverProfile.objects.all().delete()
        Truck.objects.all().delete()
        Client.objects.all().delete()
        Load.objects.all().delete()
        Task.objects.all().delete()
        self.stdout.write(self.style.SUCCESS('Existing data deleted.'))

        fake = Faker()

        # Create AdminUsers
        self.stdout.write('Creating Admin Users...')
        admin_users = []
        for i in range(options['num_admin_users']):
            user = AdminUser.objects.create_user(
                username=fake.user_name() + str(i),
                email=fake.email(),
                full_name=fake.name(),
                password='password123'
            )
            admin_users.append(user)
        self.stdout.write(f'Created {len(admin_users)} Admin Users.')

        # Create DriverProfiles
        self.stdout.write('Creating Driver Profiles...')
        driver_profiles = []
        for _ in range(options['num_drivers']):
            profile = DriverProfile.objects.create(
                phone_number=fake.unique.phone_number()[:20], # Truncate to max_length
                full_name=fake.name(),
                cargo_type_preference=fake.sentence(),
                conditions=fake.paragraph(),
                is_blocked=fake.boolean(chance_of_getting_true=10), # 10% chance of being blocked
                debt_amount=random.uniform(0.00, 500.00) if random.random() < 0.3 else 0.00, # 30% chance of having debt
                status=random.choice([choice[0] for choice in DriverProfile.DRIVER_STATUS_CHOICES]),
            )
            driver_profiles.append(profile)
        self.stdout.write(f'Created {len(driver_profiles)} Driver Profiles.')

        # Create Trucks
        self.stdout.write('Creating Trucks...')
        trucks = []
        for driver_profile in driver_profiles:
            for _ in range(options['num_trucks_per_driver']):
                truck = Truck.objects.create(
                    driver_profile=driver_profile,
                    license_plate=fake.bothify(text='??#####'),
                    vehicle_type=random.choice(['Tent', 'Konteyner', 'Muzlatgich', 'Furgon']),
                    latitude=random.uniform(36.0, 42.0), # Uzbekistan latitude range
                    longitude=random.uniform(67.0, 73.0), # Uzbekistan longitude range
                    is_active=fake.boolean(chance_of_getting_true=70), # 70% chance of being active
                    last_location_update=django_timezone.make_aware(fake.date_time_between(start_date='-1y', end_date='now', tzinfo=None))
                )
                trucks.append(truck)
        self.stdout.write(f'Created {len(trucks)} Trucks.')

        # Create Clients
        self.stdout.write('Creating Clients...')
        clients = []
        for _ in range(options['num_clients']):
            client = Client.objects.create(
                name=fake.company(),
                number=fake.unique.phone_number()[:20],
            )
            clients.append(client)
        self.stdout.write(f'Created {len(clients)} Clients.')

        # Create Loads
        self.stdout.write('Creating Loads...')
        loads = []
        for client in clients:
            for _ in range(options['num_loads_per_client']):
                load = Load.objects.create(
                    name=fake.catch_phrase(),
                    client=client,
                    is_active=fake.boolean(chance_of_getting_true=80),
                    price=random.uniform(100.00, 5000.00),
                    adress_from=fake.address(),
                    adress_to=fake.address(),
                    weight=random.uniform(1.00, 20.00),
                    required_vehicle=random.choice(['Tent', 'Konteyner', 'Muzlatgich', 'Furgon']),
                )
                loads.append(load)
        self.stdout.write(f'Created {len(loads)} Loads.')

        # Create Tasks
        self.stdout.write('Creating Tasks...')
        for _ in range(options['num_tasks']):
            random_truck = random.choice(trucks) if trucks else None
            random_client = random.choice(clients) if clients else None
            random_load = random.choice(loads) if loads else None
            
            # Ensure truck, client, and load are not None if we want to create a valid task
            if random_truck and random_client and random_load:
                status_choice = random.choice([choice[0] for choice in Task.STATUS_CHOICES])
                Task.objects.create(
                    truck=random_truck,
                    client=random_client,
                    load=random_load,
                    date=fake.date_between(start_date='-6m', end_date='today'),
                    status=status_choice,
                    paid=status_choice == 'COMPLETED' and fake.boolean(chance_of_getting_true=90), # Mostly paid if completed
                )
        self.stdout.write(f'Created {options["num_tasks"]} Tasks (some might be skipped if no related objects).')

        self.stdout.write(self.style.SUCCESS('Database populated with fake data!'))

from django.core.management.base import BaseCommand
from django.utils import timezone
from main.models import Load

class Command(BaseCommand):
    help = 'Deletes loads that have passed their expiration time.'

    def handle(self, *args, **options):
        now = timezone.now()
        expired_loads = Load.objects.filter(expires_at__isnull=False, expires_at__lte=now)
        
        count = expired_loads.count()
        if count > 0:
            expired_loads.delete()
            self.stdout.write(self.style.SUCCESS(f'Successfully deleted {count} expired loads.'))
        else:
            self.stdout.write(self.style.SUCCESS('No expired loads to delete.'))

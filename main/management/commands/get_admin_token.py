from django.core.management.base import BaseCommand
from main.models import AdminUser
from rest_framework.authtoken.models import Token

class Command(BaseCommand):
    help = 'Gets the auth token for the admin user'

    def handle(self, *args, **options):
        admin_user = AdminUser.objects.filter(username='admin').first()
        if admin_user:
            token, created = Token.objects.get_or_create(user=admin_user)
            self.stdout.write(self.style.SUCCESS(f'Admin token: {token.key}'))
        else:
            self.stdout.write(self.style.ERROR('Admin user not found.'))

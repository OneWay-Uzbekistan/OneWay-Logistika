from django.core.management.base import BaseCommand
from main.models import AdminUser
from django.core.files import File
from django.conf import settings
import os

class Command(BaseCommand):
    help = 'Sets a profile picture for the zero user'

    def handle(self, *args, **options):
        try:
            user = AdminUser.objects.get(username='zero')
            # I need to find an image file in the profile_pics directory
            # I will assume 'linus.jpg' exists
            image_path = os.path.join(settings.BASE_DIR, 'profile_pics', 'linus.jpg')

            if not os.path.exists(image_path):
                self.stdout.write(self.style.ERROR('linus.jpg not found in profile_pics/'))
                # try another image
                image_path = os.path.join(settings.BASE_DIR, 'profile_pics', 'linus_aVsChBt.jpg')
                if not os.path.exists(image_path):
                    self.stdout.write(self.style.ERROR('linus_aVsChBt.jpg not found in profile_pics/'))
                    return


            with open(image_path, 'rb') as f:
                image_file = File(f)
                user.profile_picture.save(os.path.basename(image_path), image_file)

            self.stdout.write(self.style.SUCCESS('Successfully set profile picture for zero.'))

        except AdminUser.DoesNotExist:
            self.stdout.write(self.style.ERROR('User "zero" not found.'))

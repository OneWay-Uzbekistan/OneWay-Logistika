import asyncio
from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.conf import settings

class Command(BaseCommand):
    help = 'Runs a loop to periodically delete expired loads.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting auto-deletion loop...'))
        try:
            asyncio.run(self.run_loop())
        except KeyboardInterrupt:
            self.stdout.write(self.style.SUCCESS('Auto-deletion loop stopped.'))

    async def run_loop(self):
        # Use a default interval of 60 seconds if not specified in settings
        interval = getattr(settings, 'LOAD_DELETION_INTERVAL_SECONDS', 60)
        
        while True:
            self.stdout.write(self.style.NOTICE(f'Running delete_expired_loads command...'))
            try:
                call_command('delete_expired_loads')
            except Exception as e:
                self.stderr.write(self.style.ERROR(f'An error occurred during deletion: {e}'))
            
            self.stdout.write(self.style.NOTICE(f'Sleeping for {interval} seconds...'))
            await asyncio.sleep(interval)

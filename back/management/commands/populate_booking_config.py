from django.core.management.base import BaseCommand
from Settings.models import BookingConfiguration


class Command(BaseCommand):
    help = 'Populates static booking configuration values'

    def handle(self, *args, **kwargs):
        BookingConfiguration.objects.get_or_create(
            id=1,  # Ensure you're creating or updating the record with a specific ID
            defaults={
                'petBoardingAmountPerDay': 100.00,
                'petDaycareAmountPerDay': 50.00,
            }
        )
        self.stdout.write(self.style.SUCCESS('Static booking configuration values created successfully.'))

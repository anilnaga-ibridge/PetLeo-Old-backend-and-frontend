from django.core.management.base import BaseCommand
from Settings.models import BookingConfiguration


class Command(BaseCommand):
    help = 'Populate Booking Configuration with static values'

    def handle(self, *args, **kwargs):
        try:
            BookingConfiguration.objects.get_or_create(
                id=1,
                defaults={
                    'petBoardingAmountPerDay': 100.00,
                    'petDaycareAmountPerDay': 50.00,
                }
            )
            self.stdout.write(self.style.SUCCESS('Successfully populated Booking Configuration.'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {str(e)}'))

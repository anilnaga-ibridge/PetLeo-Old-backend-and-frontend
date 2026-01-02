from django.core.management.base import BaseCommand
from MainApp.models import Services


class Command(BaseCommand):
    help = 'Populate Category and Service Choices'

    def handle(self, *args, **kwargs):
        services = [
            (1, 'boarding', 'Boarding'),
            (2, 'veterinary', 'Veterinary'),
            (3, 'grooming', 'Grooming'),
            (4, 'training', 'Training'),
            (5, 'walking', 'Walking'),
            (6, 'daycare', 'Daycare'),
            (7, 'pet_sitter_list', 'Pet Sitter'),
            (8, 'pet_store_list', 'Pet Store'),
        ]

        Services.create_service_choices(services)

        self.stdout.write(self.style.SUCCESS('Successfully populated Services.'))



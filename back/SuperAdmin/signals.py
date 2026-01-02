# In a new file named signals.py within your MainApp directory

from django.db.models.signals import post_migrate
from django.dispatch import receiver
from StaticServices.models import Services
from SuperAdmin.models import SuperAdmin


@receiver(post_migrate)
def create_superadmin(sender, **kwargs):
    if sender.name == 'SuperAdmin':
        email = 'test669922@gmail.com'  # Static email
        contact = '1234567890'  # Static contact
        password = 'superpassword'  # Static password
        # Add services dynamically based on the `Services` model
        services = Services.objects.filter(name__in=[
            'Boarding', 'Day Care', 'Veterinary', 'Grooming',
            'Training', 'Walking', 'Pet Sitter', 'Pet Store'
        ])

        if not SuperAdmin.objects.filter(email=email).exists():
            superadmin = SuperAdmin.objects.create_superadmin(
                email=email,
                contact=contact,
                password=password
            )
            # Assign services to SuperAdmin if services exist
            if services.exists():
                superadmin.services.set(services)
                print("SuperAdmin created successfully")

        # if not SuperAdmin.objects.filter(email=email).exists():
        #     SuperAdmin.objects.create_superadmin(email=email, contact=contact, password=password, services=services)
        #     print("SuperAdmin created successfully")




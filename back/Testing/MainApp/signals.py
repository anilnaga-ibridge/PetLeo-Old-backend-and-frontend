# In a new file named signals.py within your MainApp directory

from django.db.models.signals import post_migrate
from django.dispatch import receiver
from django.conf import settings
from .models import SuperAdmin


@receiver(post_migrate)
def create_superadmin(sender, **kwargs):
    if sender.name == 'MainApp':  # Ensure this runs only for your MainApp
        email = 'sushiltelangana@gmail.com'  # Static email
        contact = '1234567890'  # Static contact
        password = 'superpassword'  # Static password

        if not SuperAdmin.objects.filter(email=email).exists():
            SuperAdmin.objects.create_superadmin(email=email, contact=contact, password=password)
            print("SuperAdmin created successfully")


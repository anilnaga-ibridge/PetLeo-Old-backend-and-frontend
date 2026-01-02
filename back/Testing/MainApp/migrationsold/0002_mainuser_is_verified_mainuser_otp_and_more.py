# ServiceProviderApp/migrations/0002_auto_<timestamp>_add_initial_services.py

from django.db import migrations


def create_initial_services(apps, schema_editor):
    Service = apps.get_model('MainApp', 'Service')
    initial_services = [
        {"id": 1, "name": "clinic", "permission_codename": "access_clinic"},
        {"id": 2, "name": "pharmacy", "permission_codename": "access_pharmacy"},
        {"id": 3, "name": "diagnostics", "permission_codename": "access_diagnostics"},
        {"id": 4, "name": "grooming", "permission_codename": "access_grooming"},
        {"id": 5, "name": "store", "permission_codename": "access_store"},
    ]
    for service in initial_services:
        Service.objects.create(**service)


class Migration(migrations.Migration):

    dependencies = [
        ('MainApp', '0001_initial'),  # Adjust this according to your previous migration
    ]

    operations = [
        migrations.RunPython(create_initial_services),
    ]

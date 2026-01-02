from django.apps import AppConfig
from django.core.management import call_command


class SettingsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'Settings'

    # def ready(self):
    #     try:
    #         call_command('populate_booking_config')
    #         call_command('populate_business_hours')
    #         call_command('populate_grooming_hours')
    #         call_command('populate_training_hours')
    #     except Exception as e:
    #         print(f"Failed to run populate_bookingConfig: {e}")
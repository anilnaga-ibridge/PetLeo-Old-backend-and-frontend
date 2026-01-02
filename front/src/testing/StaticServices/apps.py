from django.apps import AppConfig
from django.core.management import call_command


class StaticservicesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'StaticServices'

    # def ready(self):
    #     try:
    #         call_command('populate_services')
    #         call_command('delete_expired_otps')
    #         call_command('populate_choices')
    #         call_command('populate_grooming_choices')
    #     except Exception as e:
    #         print(f"Failed to run populate_bookingConfig: {e}")
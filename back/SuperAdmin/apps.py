from django.apps import AppConfig


class SuperadminConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'SuperAdmin'

    def ready(self):
        import SuperAdmin.signals
        import SuperAdmin.StaffRolesAndPermissions.signals

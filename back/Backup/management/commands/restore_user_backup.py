# Backup/management/commands/restore_user_backup.py
from django.core.management.base import BaseCommand
from Backup.models import MainUser_backup
from ServiceProvider.models import MainUser
from Backup.utils import DynamicBackupManager


class Command(BaseCommand):
    help = "Restore deleted user and all related data"

    def add_arguments(self, parser):
        parser.add_argument('user_id', type=str)

    def handle(self, *args, **options):
        backup = MainUser_backup.objects.get(original_id=options['user_id'])
        data = {
            field.name: getattr(backup, field.name)
            for field in MainUser_backup._meta.fields
            if field.name not in ['id', 'original_id', 'deleted_at']
        }
        data['id'] = backup.original_id
        user = MainUser.objects.create(**data)
        DynamicBackupManager(user).restore_all_related_data()
        self.stdout.write(self.style.SUCCESS("✅ Restore successful"))

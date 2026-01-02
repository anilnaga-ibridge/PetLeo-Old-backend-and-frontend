# Backup/admin.py
from django.contrib import admin, messages
from Backup.models import MainUser_backup
from ServiceProvider.models import MainUser
from Backup.utils import DynamicBackupManager

@admin.register(MainUser_backup)
class MainUserBackupAdmin(admin.ModelAdmin):
    list_display = ['original_id', 'fullName', 'email', 'deleted_at']
    actions = ['restore_user_and_data']

    def restore_user_and_data(self, request, queryset):
        for backup in queryset:
            try:
                data = {
                    field.name: getattr(backup, field.name)
                    for field in backup._meta.fields
                    if field.name not in ['id', 'original_id', 'deleted_at']
                }
                data['id'] = backup.original_id
                user = MainUser.objects.create(**data)
                DynamicBackupManager(user).restore_all_related_data()
                messages.success(request, f"✅ Restored {user.fullName}")
            except Exception as e:
                messages.error(request, f"❌ Failed to restore {backup.original_id}: {e}")

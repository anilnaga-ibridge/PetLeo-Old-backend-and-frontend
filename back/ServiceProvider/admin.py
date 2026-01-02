# from django.contrib import admin
# from .models import MainUser
# from Backup.dynamic_backup import backup_user_and_related_data

# @admin.register(MainUser)
# class MainUserAdmin(admin.ModelAdmin):
#     list_display = ('email', 'is_active', 'date_joined')  # Customize fields if needed
#     actions = ['backup_and_delete_selected_users']

#     def backup_and_delete_selected_users(self, request, queryset):
#         total = queryset.count()
#         for user in queryset:
#             backup_user_and_related_data(user)
#             user.delete()
#         self.message_user(request, f"{total} user(s) successfully backed up and deleted.")
    
#     backup_and_delete_selected_users.short_description = "🔐 Backup & Delete Selected Users"

    
from django.contrib import admin
from .models import MainUser
from Backup.dynamic_backup import backup_user_and_related_data

@admin.register(MainUser)
class MainUserAdmin(admin.ModelAdmin):
    list_display = ('email', 'is_active', 'createdAt')  # Using fields that exist
    # list_filter = ('is_active')  # Now correctly referencing an existing field
    search_fields = ('email', 'contact', 'fullName')
    readonly_fields = ('createdAt', 'updatedAt')
    actions = ['backup_and_delete_selected_users']

    def backup_and_delete_selected_users(self, request, queryset):
        total = queryset.count()
        for user in queryset:
            backup_user_and_related_data(user)
            user.delete()
        self.message_user(request, f"{total} user(s) successfully backed up and deleted.")
    
    backup_and_delete_selected_users.short_description = "🔐 Backup & Delete Selected Users"
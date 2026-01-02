from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import SuperAdmin


class SuperAdminAdmin(BaseUserAdmin):
    list_display = ('email', 'contact', 'first_name', 'last_name', 'is_active', 'is_superuser')
    list_filter = ('is_superuser',)
    fieldsets = (
        (None, {'fields': ('email', 'contact', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name')}),
        ('Permissions', {'fields': ('is_active', 'is_superuser', 'services')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'contact', 'password1', 'password2'),
        }),
    )
    search_fields = ('email', 'contact')
    ordering = ('email',)
    filter_horizontal = ()


admin.site.register(SuperAdmin, SuperAdminAdmin)

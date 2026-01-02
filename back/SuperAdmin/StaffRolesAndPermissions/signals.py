# roles/signals.py

from django.db.models.signals import post_save
from django.dispatch import receiver
from Subscription.models import Subscription
from Plans.models import PlanChildServicePermission
from django.db.models.signals import post_migrate
from django.utils.text import slugify
from SuperAdmin.models import StaffRoles, StaffRolesAndPermissions
from StaticServices.models import ChildServices


# @receiver(post_migrate)
# def create_default_roles(sender, **kwargs):
#     # Check if default roles already exist, avoid duplication
#     if not StaffRoles.objects.filter(role='Assistant').exists():
#         # Create Admin Role
#         admin_role = StaffRoles.objects.create(
#             role='Assistant',
#             role_value=slugify('Assistant').lower(),
#             description='Assists with the work as per given instructions.',
#             created_by='test669922@gmail.com',  # You can update this with your system's email or a dynamic value
#             is_default=True
#          )
        
#         # Assign permissions to the Admin role for each child service
#         for service in ChildServices.objects.all():
#             StaffRolesAndPermissions.objects.create(
#                 role=admin_role,
#                 child_service=service,
#                 can_view=True,
#                 can_create=True,
#                 can_edit=True,
#                 can_delete=True,
#                 can_view_globally=True
#             )

#     if not StaffRoles.objects.filter(role='Receptionist').exists():
#         # Create User Role
#         user_role = StaffRoles.objects.create(
#             role='Receptionist',
#             role_value=slugify('Receptionist').lower(),
#             description='Assists with the Billing and Appointments.',
#             created_by='test669922@gmail.com',
#             is_default=True
#         )
        
#         # Assign limited permissions to the User role for each child service
#         for service in ChildServices.objects.all():
#             StaffRolesAndPermissions.objects.create(
#                 role=user_role,
#                 child_service=service,
#                 can_view=True,
#                 can_create=False,
#                 can_edit=False,
#                 can_delete=False,
#                 can_view_globally=False
#             )



@receiver(post_save, sender=Subscription)
def create_default_roles_for_company_user(sender, instance, created, **kwargs):
    user = instance.user
    if user.role != 'company' or not instance.is_active():
        return

    plan = instance.plan
    allowed_service_ids = PlanChildServicePermission.objects.filter(plan=plan).values_list('child_service_id', flat=True)

    # Get default roles from SuperAdmin (user=None, is_default=True)
    default_roles = StaffRoles.objects.filter(is_default=True)

    for default_role in default_roles:
        new_role = StaffRoles.objects.create(
            user=user,
            role=default_role.role,
            role_value=default_role.role_value,
            created_by='auto@system.com'
        )
        # Add child services that are part of user's plan
        new_services = default_role.child_services.filter(id__in=allowed_service_ids)
        new_role.child_services.set(new_services)

        # Duplicate permissions
        default_perms = StaffRolesAndPermissions.objects.filter(role=default_role, child_service__in=new_services)

        for perm in default_perms:
            plan_perm = PlanChildServicePermission.objects.filter(plan=plan, child_service=perm.child_service).first()
            if not plan_perm:
                continue  # skip if not in plan

            StaffRolesAndPermissions.objects.create(
                role=new_role,
                child_service=perm.child_service,
                can_view=perm.can_view and plan_perm.can_view,
                can_view_globally=perm.can_view_globally and plan_perm.can_view_globally,
                can_create=perm.can_create and plan_perm.can_create,
                can_edit=perm.can_edit and plan_perm.can_edit,
                can_delete=perm.can_delete and plan_perm.can_delete,
            )

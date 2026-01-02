from django.db import models, transaction
from django.db.models.signals import pre_save, post_delete
from django.dispatch import receiver
from django.utils import timezone
from StaticServices.models import ChildServices
from Plans.models import Plans


class Roles(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(unique=True, max_length=255)
    role_name = models.CharField()
    sub_title = models.CharField(unique=True, max_length=255)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    coupon_discount = models.CharField(max_length=255, unique=True, null=True, blank=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)
    updatedAt = models.DateTimeField(default=timezone.now)
    child_services = models.ManyToManyField(
        ChildServices,
        through='RoleChildServicePermission',
        related_name='roles',
        blank=True
    )
    # plans = models.ForeignKey(Plans, on_delete=models.CASCADE)

    def __str__(self):
        return self.role_name


class RoleChildServicePermission(models.Model):
    role = models.ForeignKey(Roles, on_delete=models.CASCADE)
    child_service = models.ForeignKey(ChildServices, on_delete=models.CASCADE, related_name='company_role_permissions')
    can_view = models.BooleanField(default=False)
    can_view_globally = models.BooleanField(default=False)
    can_create = models.BooleanField(default=False)
    can_edit = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)

    class Meta:
        unique_together = ('role', 'child_service')

    def __str__(self):
        return f"Role: {self.role.role_name}, Child Service: {self.child_service.name}"


# @receiver(pre_save, sender=Roles)
# def set_serial_number(sender, instance, **kwargs):
#     if instance._state.adding:  # Only for new records
#         # Increment serial numbers of all existing records
#         with transaction.atomic():
#             sender.objects.all().update(serial_number=models.F('serial_number') + 1)
#         # Set the new record's serial number to 1
#         instance.serial_number = 1
# # def set_serial_number(sender, instance, **kwargs):
# #     if instance._state.adding:  # Only set serial number if the record is new
# #         last_record = sender.objects.order_by('-serial_number').first()
# #         instance.serial_number = (last_record.serial_number + 1) if last_record else 1


# @receiver(post_delete, sender=Roles)
# def adjust_serial_numbers_on_delete(sender, instance, **kwargs):
#     # Adjust the serial numbers of remaining records after deletion
#     with transaction.atomic():
#         instances = sender.objects.order_by('serial_number')  # Order by ascending serial numbers
#         for index, record in enumerate(instances, start=1):
#             if record.serial_number != index:
#                 record.serial_number = index
#                 record.save(update_fields=['serial_number'])


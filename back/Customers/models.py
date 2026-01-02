import re
import uuid

from django.db import models, transaction
from django.db.models.signals import pre_save, post_delete
from django.dispatch import receiver
from django.utils import timezone

from ServiceProvider.models import MainUser
from DynamicPets.models import PetType, PetBreed


class Customer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="customers_lists")
    # serial_number = models.IntegerField(editable=False, unique=True, null=True)
    # token = models.CharFiel d(max_length=500, null=True, blank=True)
    reset_password_token = models.CharField(max_length=32, null=True, blank=True)
    reset_password_expiry = models.DateTimeField(null=True, blank=True)
    fullName = models.CharField(max_length=55, null=True, blank=True)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=55, null=True, blank=True)
    password = models.CharField(max_length=500, null=True, blank=True)
    gender = models.CharField(max_length=50, null=True, blank=True)
    avatar = models.FileField(upload_to='Customer_avatar/', null=True, blank=True, max_length=500)
    avatar_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    # pets = models.JSONField(default=dict, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    createdAt = models.DateTimeField(default=timezone.now)
    status = models.CharField(default='', null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    role = models.CharField(default='customer')
    updatedAt = models.DateTimeField(default=timezone.now)

    def save(self, *args, **kwargs):
        if not self.reset_password_expiry:
            self.reset_password_expiry = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.fullName


class Pet(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="pets_lists")
    # serial_number = models.IntegerField(editable=False, unique=True, null=True)
    owner = models.ForeignKey(Customer, on_delete=models.CASCADE)
    petName = models.CharField(default='', null=True, blank=True)
    petType = models.ForeignKey(PetType, on_delete=models.CASCADE, null=True, blank=True)
    breed = models.ForeignKey(PetBreed, on_delete=models.CASCADE, null=True, blank=True)
    # petType = models.CharField(default='', null=True, blank=True)
    # breed = models.CharField(default='', null=True, blank=True)
    dateOfBirth = models.CharField(max_length=55, null=True, blank=True)
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=55, null=True, blank=True)
    weight = models.DecimalField(max_digits=10, decimal_places=2)
    weightUnit = models.CharField(default='', null=True, blank=True)
    height = models.DecimalField(max_digits=10, decimal_places=2)
    heightUnit = models.CharField(default='', null=True, blank=True)
    additionalInfo = models.CharField(default='', null=True, blank=True)
    status = models.BooleanField(default=False)
    avatar = models.FileField(upload_to='Pet_avatar/', null=True, blank=True, max_length=500)
    avatar_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    createdAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.petName


# @receiver(pre_save, sender=Customer)
# @receiver(pre_save, sender=Pet)
# def set_serial_number(sender, instance, **kwargs):
#     if instance._state.adding:  # Only for new records
#         # Increment serial numbers of all existing records
#         with transaction.atomic():
#             sender.objects.all().update(serial_number=models.F('serial_number') + 1)
#         # Set the new record's serial number to 1
#         instance.serial_number = 1


# @receiver(post_delete, sender=Customer)
# @receiver(post_delete, sender=Pet)
# def adjust_serial_numbers_on_delete(sender, instance, **kwargs):
#     # Adjust the serial numbers of remaining records after deletion
#     with transaction.atomic():
#         instances = sender.objects.order_by('serial_number')  # Order by ascending serial numbers
#         for index, record in enumerate(instances, start=1):
#             if record.serial_number != index:
#                 record.serial_number = index
#                 record.save(update_fields=['serial_number'])
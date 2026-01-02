import string
import random
from django.db import models, transaction
from django.db.models.signals import pre_save, post_delete
from django.dispatch import receiver

from ServiceProvider.models import MainUser

def generate_random_id(length=12):
    """Generate a random alphanumeric string of given length."""
    chars = string.ascii_letters + string.digits  # a-z, A-Z, 0-9
    return ''.join(random.choices(chars, k=length))

class BookingConfiguration(models.Model):
    id = models.CharField(
        primary_key=True, 
        max_length=12, 
        unique=True, 
        editable=False, 
        default=generate_random_id
    )
    # id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="booking_config", blank=True, null=True)
    petBoardingAmountPerDay = models.DecimalField(decimal_places=2, max_digits=10, null=True, blank=True)
    petDaycareAmountPerDay = models.DecimalField(decimal_places=2, max_digits=10, null=True, blank=True)
    createdAt = models.DateTimeField(auto_now_add=True)
    updatedAt = models.DateTimeField(auto_now=True)

    def __str__(self):
        def __str__(self):
            return f"BookingConfiguration {self.id} for User {self.user} (Updated: {self.updatedAt.strftime('%Y-%m-%d %H:%M:%S')})"


class BusinessHours(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="business_hours", blank=True, null=True)
    day_of_week = models.CharField(
        max_length=9,  # 'Monday', 'Tuesday', etc.
        choices=[
            ('Monday', 'Monday'),
            ('Tuesday', 'Tuesday'),
            ('Wednesday', 'Wednesday'),
            ('Thursday', 'Thursday'),
            ('Friday', 'Friday'),
            ('Saturday', 'Saturday'),
            ('Sunday', 'Sunday'),
        ]
    )
    opens_at = models.CharField(null=True, blank=True)
    closes_at = models.CharField(null=True, blank=True)
    breaks = models.JSONField(default=list)
    is_day_off = models.BooleanField(default=False)

    def __str__(self):
        return self.id

    def to_dict(self):
        return {
            'id': self.id,
            'day_of_week': self.day_of_week,
            'breaks': self.breaks,
            'opens_at': self.opens_at,
            'closes_at': self.closes_at,
            'is_day_off': self.is_day_off,
        }


class GroomingHours(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="grooming_hours", blank=True, null=True)
    day_of_week = models.CharField(
        max_length=9,  # 'Monday', 'Tuesday', etc.
        choices=[
            ('Monday', 'Monday'),
            ('Tuesday', 'Tuesday'),
            ('Wednesday', 'Wednesday'),
            ('Thursday', 'Thursday'),
            ('Friday', 'Friday'),
            ('Saturday', 'Saturday'),
            ('Sunday', 'Sunday'),
        ]
    )
    opens_at = models.CharField(null=True, blank=True)
    closes_at = models.CharField(null=True, blank=True)
    breaks = models.JSONField(default=list)
    is_day_off = models.BooleanField(default=False)

    def __str__(self):
        return self.id

    def to_dict(self):
        return {
            'id': self.id,
            'day_of_week': self.day_of_week,
            'breaks': self.breaks,
            'opens_at': self.opens_at,
            'closes_at': self.closes_at,
            'is_day_off': self.is_day_off,
        }


class TrainingHours(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="training_hours", blank=True, null=True)
    day_of_week = models.CharField(
        max_length=9,  # 'Monday', 'Tuesday', etc.
        choices=[
            ('Monday', 'Monday'),
            ('Tuesday', 'Tuesday'),
            ('Wednesday', 'Wednesday'),
            ('Thursday', 'Thursday'),
            ('Friday', 'Friday'),
            ('Saturday', 'Saturday'),
            ('Sunday', 'Sunday'),
        ]
    )
    opens_at = models.CharField(null=True, blank=True)
    closes_at = models.CharField(null=True, blank=True)
    breaks = models.JSONField(default=list)
    is_day_off = models.BooleanField(default=False)

    def __str__(self):
        return self.id

    def to_dict(self):
        return {
            'id': self.id,
            'day_of_week': self.day_of_week,
            'breaks': self.breaks,
            'opens_at': self.opens_at,
            'closes_at': self.closes_at,
            'is_day_off': self.is_day_off,
        }


class Commission(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name="commission", blank=True, null=True)
    # serial_number = models.IntegerField(editable=False, unique=True)
    title = models.CharField(null=True, blank=True, max_length=255)
    commission_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="The commission amount, either as a percentage or fixed amount."
    )
    commissionType = models.CharField(null=True, blank=True, max_length=55)
    type = models.CharField(max_length=255, blank=True, null=True)
    is_default = models.BooleanField(default=False)


# @receiver(pre_save, sender=Commission)
# def set_serial_number(sender, instance, **kwargs):
#     if instance._state.adding:  # Only for new records
#         # Increment serial numbers of all existing records
#         with transaction.atomic():
#             sender.objects.all().update(serial_number=models.F('serial_number') + 1)
#         # Set the new record's serial number to 1
#         instance.serial_number = 1
# def set_serial_number(sender, instance, **kwargs):
#     if instance._state.adding:  # Only set serial number if the record is new
#         last_record = Commission.objects.order_by('-serial_number').first()
#         instance.serial_number = (last_record.serial_number + 1) if last_record else 1


# @receiver(post_delete, sender=Commission)
# def adjust_serial_numbers_on_delete(sender, instance, **kwargs):
#     # Adjust the serial numbers of remaining records after deletion
#     with transaction.atomic():
#         instances = sender.objects.order_by('serial_number')  # Order by ascending serial numbers
#         for index, record in enumerate(instances, start=1):
#             if record.serial_number != index:
#                 record.serial_number = index
#                 record.save(update_fields=['serial_number'])

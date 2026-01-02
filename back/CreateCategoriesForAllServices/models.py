from django.db import models
from django.db.models.signals import pre_save, post_delete
from django.dispatch import receiver
from django.utils import timezone

from ServiceProvider.models import MainUser
from StaticServices.models import Services


class AllCategories(models.Model):
    id = models.AutoField(primary_key=True)
    # user = models.ForeignKey(MainUser, on_delete=models.CASCADE)
    serial_number = models.IntegerField(editable=False, unique=True, null=True)
    services = models.ForeignKey(Services, on_delete=models.CASCADE)
    categoryName = models.CharField(default='', null=True, blank=True)
    categoryImage = models.FileField(max_length=500, upload_to='Category_Images/', null=True, blank=True)
    categoryImage_size = models.CharField(default='', blank=True, null=True)
    # subCategory = models.CharField(default='', null=True, blank=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)
    updatedAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.categoryName


@receiver(pre_save, sender=AllCategories)
def set_serial_number(sender, instance, **kwargs):
    if instance._state.adding:  # Only set serial number if the record is new
        last_record = sender.objects.order_by('-serial_number').first()
        instance.serial_number = (last_record.serial_number + 1) if last_record else 1


@receiver(post_delete, sender=AllCategories)
def adjust_serial_numbers_on_delete(sender, instance, **kwargs):
    # Adjust the serial numbers of remaining records after deletion
    instances = sender.objects.order_by('serial_number')
    for index, record in enumerate(instances, start=1):
        if record.serial_number != index:
            record.serial_number = index
            record.save()
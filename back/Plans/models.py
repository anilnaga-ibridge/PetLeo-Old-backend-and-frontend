from django.db import models, transaction
from django.db.models.signals import pre_save, post_delete
from django.dispatch import receiver
from django.utils import timezone
from StaticServices.models import ChildServices


class Plans(models.Model):
    SUBSCRIPTION_CHOICES = [
        ('monthly', 'Monthly'),
        ('annual', 'Annual'),
    ]
    id = models.AutoField(primary_key=True)
    # serial_number = models.IntegerField(editable=False, unique=True, null=True)
    title = models.CharField(max_length=255)
    role_name = models.CharField()
    role = models.CharField(default='')
    sub_title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    features = models.JSONField(default=dict, blank=True, null=True)
    current = models.BooleanField(default=False)
    monthlyPrice = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    yearlyPrice = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    coupon_discount = models.CharField(max_length=255, null=True, blank=True)
    status = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)
    updatedAt = models.DateTimeField(default=timezone.now)
    child_services = models.ManyToManyField(
        ChildServices,
        through='PlanChildServicePermission',
        related_name='plans',
        blank=True
    )
    subscription_type = models.CharField(
        max_length=10, choices=SUBSCRIPTION_CHOICES, default='monthly'
    )
    
    def save(self, *args, **kwargs):
        self.role = self.role.lower()
        super(Plans, self).save(*args, **kwargs)

    def __str__(self):
        return self.title


class PlanChildServicePermission(models.Model):
    plan = models.ForeignKey(Plans, on_delete=models.CASCADE)
    child_service = models.ForeignKey(ChildServices, on_delete=models.CASCADE)
    can_view = models.BooleanField(default=False)
    can_view_globally = models.BooleanField(default=False)
    can_create = models.BooleanField(default=False)
    can_edit = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)

    class Meta:
        unique_together = ('plan', 'child_service')

    def __str__(self):
        return f"Plan: {self.plan.role_name}, Child Service: {self.child_service.name}"
    


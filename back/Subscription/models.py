import uuid
from django.db import models
from django.utils import timezone
from datetime import timedelta
from Plans.models import Plans  # Adjust based on actual path
from ServiceProvider.models import MainUser


class Subscription(models.Model):
    SUBSCRIPTION_STATUS_CHOICES = [
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(MainUser, on_delete=models.CASCADE, related_name='user_subscriptions')
    plan = models.ForeignKey(Plans, on_delete=models.CASCADE, related_name='subscriptions')
    status = models.CharField(max_length=20, choices=SUBSCRIPTION_STATUS_CHOICES, default='active')
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    auto_renew = models.BooleanField(default=True)
    createdAt = models.DateTimeField(default=timezone.now)
    deletedAt = models.DateTimeField(null=True, blank=True)
    updatedAt = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        """Set the subscription end date based on the plan type."""
        if not self.end_date:
            self.end_date = self.calculate_end_date()
        super().save(*args, **kwargs)

    def calculate_end_date(self):
        """Calculate the subscription end date based on the plan type."""
        if self.plan.subscription_type == 'monthly':
            return self.start_date + timedelta(days=30)
        elif self.plan.subscription_type == 'annual':
            return self.start_date + timedelta(days=365)
        return self.start_date

    def is_active(self):
        today = timezone.now().date()

        # Use end_date directly if it's already a date
        return self.end_date >= today and self.status == 'active'

    def renew_subscription(self):
        """Renew the subscription by extending the end date."""
        if self.status == 'expired':
            self.start_date = timezone.now().date()
        self.end_date = self.calculate_end_date()
        self.status = 'active'
        self.save()

    def cancel_subscription(self):
        """Cancel the subscription."""
        self.status = 'cancelled'
        self.save()

    def __str__(self):
        return f"{self.user.fullName} - {self.plan.title} ({self.status})"

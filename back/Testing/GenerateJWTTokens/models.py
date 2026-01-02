from django.db import models
from django.utils.timezone import now, timedelta

class TokenStore(models.Model):
    user = models.ForeignKey('SuperAdmin', on_delete=models.CASCADE)
    refresh_token = models.TextField()
    expiry_date = models.DateTimeField(default=lambda: now() + timedelta(days=7))  # Adjust as needed

    def is_valid(self):
        return now() < self.expiry_date

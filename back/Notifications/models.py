from django.db import models
from ServiceProvider.models import MainUser
from SuperAdmin.models import SuperAdmin
from SupportAndTicket.models import Ticket

class Message(models.Model):
    sender = models.ForeignKey('SuperAdmin.SuperAdmin', on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class MessageRecipient(models.Model):
    message = models.ForeignKey(Message, on_delete=models.CASCADE)
    recipient = models.ForeignKey(MainUser, on_delete=models.CASCADE)
    is_read = models.BooleanField(default=False)
    received_at = models.DateTimeField(auto_now_add=True)


class FirebaseToken(models.Model):
    user = models.ForeignKey(
        MainUser, null=True, blank=True, on_delete=models.CASCADE
    )
    super_admin = models.ForeignKey(
        SuperAdmin, null=True, blank=True, on_delete=models.CASCADE
    )
    token = models.CharField(max_length=500, unique=True)

    def __str__(self):
        return f"{self.user or self.super_admin} - {self.token}"


class Notification(models.Model):
    user = models.ForeignKey(SuperAdmin, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    message = models.TextField()
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="notifications")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.user.email}"


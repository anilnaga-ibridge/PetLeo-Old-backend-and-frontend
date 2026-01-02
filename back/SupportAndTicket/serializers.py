import os
from django.conf import settings
from rest_framework import serializers
from .models import Ticket
from ServiceProvider.models import MainUser

class TicketSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=MainUser.objects.all(), required=False)
    attachment_size = serializers.FloatField(read_only=True)  # Store file size in MB

    class Meta:
        model = Ticket
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]

    def save_attachment(self, file):
        """Handles saving the file, returning the relative path and size."""
        media_folder = os.path.join(settings.MEDIA_ROOT, "ticket_attachments")
        if not os.path.exists(media_folder):
            os.makedirs(media_folder)  # Ensure folder exists

        file_path = os.path.join(media_folder, file.name)
        with open(file_path, "wb+") as destination:
            for chunk in file.chunks():
                destination.write(chunk)

        file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
        return os.path.relpath(file_path, settings.MEDIA_ROOT), round(file_size_in_mbs, 2)

    def create(self, validated_data):
        """Handles ticket creation with file upload."""
        attachment = validated_data.pop("attachment", None)
        ticket = Ticket.objects.create(**validated_data)

        if attachment:
            relative_path, file_size = self.save_attachment(attachment)
            ticket.attachment = relative_path
            ticket.attachment_size = file_size
            ticket.save()

        return ticket

    def update(self, instance, validated_data):
        """Handles ticket update, ensuring the old file is removed if a new one is uploaded."""
        attachment = validated_data.pop("attachment", None)

        # Update instance fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if attachment:
            # Delete old file if exists
            if instance.attachment:
                old_file_path = os.path.join(settings.MEDIA_ROOT, instance.attachment)
                if os.path.exists(old_file_path):
                    os.remove(old_file_path)

            # Save new file
            relative_path, file_size = self.save_attachment(attachment)
            instance.attachment = relative_path
            instance.attachment_size = file_size

        instance.save()
        return instance

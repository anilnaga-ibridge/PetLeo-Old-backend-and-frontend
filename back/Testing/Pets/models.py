import random
import string
from django.db import models
from django.utils.text import slugify


class PetType(models.Model):
    id = models.TextField(primary_key=True, max_length=50, editable=False)
    name = models.CharField(max_length=255, null=True, blank=False)
    key = models.CharField(default='', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def generate_custom_id(self):
        while True:
            slug = slugify(self.name)
            rand = ''.join(random.choices(string.ascii_letters + string.digits, k=6))
            custom_id = f"{slug}_{rand}"
            if not PetType.objects.filter(id=custom_id).exists():
                return custom_id

    def save(self, *args, **kwargs):
        if not self.id:
            self.id = self.generate_custom_id()
        if not self.key:
            self.key = slugify(self.name).replace("-", "_")
        super().save(*args, **kwargs)

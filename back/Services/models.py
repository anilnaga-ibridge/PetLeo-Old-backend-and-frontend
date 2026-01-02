from django.db import models


class Services(models.Model):
    id = models.AutoField(primary_key=True, unique=True)
    name = models.CharField(max_length=50, unique=True)
    display = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    status = models.BooleanField(default=True)
    
    def __str__(self):
        return self.display
    

class ChildServices(models.Model):
    service = models.ForeignKey(Services, related_name="permissions", on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    value = models.CharField(max_length=50, unique=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    viewOnly = models.BooleanField(default=False)
    viewGlobally = models.BooleanField(default=False)
    can_create = models.BooleanField(default=False)
    can_edit = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)
    status = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ('service', 'value')
        
    def __str__(self):
        return f"{self.name} ({self.service.display})"
    

from django.db import models


class Services(models.Model):
    id = models.AutoField(primary_key=True)  # Auto-incrementing primary key
    name = models.CharField(max_length=255)
    display = models.CharField(max_length=255)


    @classmethod
    def create_service_choices(cls, choices):
        for _, choice_name, choice_display in choices:
            cls.objects.update_or_create(name=choice_name, defaults={'display': choice_display})

    def __str__(self):
        try:
            return self.name
        except Exception as e:
            print(f"Error in __str__ for Services: {e}")
            return str(self.id)
    

class ChildServices(models.Model):
    service = models.ForeignKey(Services, related_name="permissions", on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    value = models.CharField(max_length=255, unique=True)
    viewOnly = models.BooleanField(default=False)
    viewGlobally = models.BooleanField(default=False)
    create = models.BooleanField(default=False)
    edit = models.BooleanField(default=False)
    delete = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} ({self.service.display})"
    
# # 1 Backup/utils.py
# import os
# from django.apps import apps
# from django.db import models
# from django.utils.timezone import now

# class DynamicBackupManager:
#     def __init__(self, user_instance):
#         self.user = user_instance
#         self.user_model = type(user_instance)
#         self.user_id = user_instance.id
#         self.related_models = self.get_related_models()

#     def get_related_models(self):
#         related = []
#         for model in apps.get_models():
#             for field in model._meta.get_fields():
#                 if field.is_relation and hasattr(field, 'related_model') and field.related_model == self.user_model:
#                     related.append((model, field.name))
#         return related

#     def backup_all_related_data(self):
#         for model, field_name in self.related_models:
#             related_objects = model.objects.filter(**{field_name: self.user})
#             for obj in related_objects:
#                 self.backup_instance(obj)

#     def backup_instance(self, obj):
#         model_name = obj._meta.model_name
#         try:
#             backup_model = apps.get_model('Backup', f'{model_name}_backup')
#         except LookupError:
#             return

#         data = {}
#         for field in obj._meta.fields:
#             if isinstance(field, models.FileField):
#                 data[field.name] = self.backup_file(getattr(obj, field.name))
#             elif field.name != 'id':
#                 data[field.name] = getattr(obj, field.name)

#         data['original_id'] = obj.id
#         data['user_id'] = self.user_id
#         data['deleted_at'] = now()
#         backup_model.objects.create(**data)

    # def backup_file(self, file_field):
    #     if not file_field or not hasattr(file_field, 'path') or not os.path.exists(file_field.path):
    #         return None
    #     from django.conf import settings
    #     backup_folder = os.path.join(settings.MEDIA_ROOT, 'backup')
    #     os.makedirs(backup_folder, exist_ok=True)
    #     backup_path = os.path.join(backup_folder, os.path.basename(file_field.name))
    #     with open(file_field.path, 'rb') as src, open(backup_path, 'wb') as dst:
    #         dst.write(src.read())
    #     return f"backup/{os.path.basename(file_field.name)}"

#     def restore_all_related_data(self):
#         for model, field_name in self.related_models:
#             model_name = model._meta.model_name
#             try:
#                 backup_model = apps.get_model('Backup', f'{model_name}_backup')
#             except LookupError:
#                 continue

#             backups = backup_model.objects.filter(user_id=self.user_id)
#             for backup in backups:
#                 data = {
#                     field.name: getattr(backup, field.name)
#                     for field in backup_model._meta.fields
#                     if field.name not in ['id', 'user_id', 'original_id', 'deleted_at']
#                 }
#                 data[field_name] = self.user
#                 model.objects.update_or_create(id=backup.original_id, defaults=data)


#2 Backup/utils.py
import os
import uuid
from django.apps import apps
from django.db import models, transaction
from django.utils.timezone import now
from django.db.utils import DatabaseError

class DynamicBackupManager:
    def __init__(self, user_instance):
        self.user = user_instance
        self.user_model = type(user_instance)
        self.user_id = user_instance.id
        self.related_models = self.get_related_models()

    def get_related_models(self):
        related = []
        for model in apps.get_models():
            for field in model._meta.get_fields():
                if field.is_relation and hasattr(field, 'related_model') and field.related_model == self.user_model:
                    related.append((model, field.name))
        return related

    def backup_all_related_data(self):
        # Use a new transaction for each model to prevent cascading failures
        for model, field_name in self.related_models:
            try:
                with transaction.atomic():
                    self._backup_model_data(model, field_name)
            except DatabaseError as e:
                print(f"Skipping backup for {model.__name__}.{field_name} due to error: {str(e)}")
                continue

    def _backup_model_data(self, model, field_name):
        field = model._meta.get_field(field_name)
        
        # Handle different field types appropriately
        if hasattr(field, 'target_field'):
            # For ForeignKey fields
            if isinstance(field.target_field, models.UUIDField):
                filter_value = uuid.UUID(str(self.user_id)) if not isinstance(self.user_id, uuid.UUID) else self.user_id
            elif isinstance(field.target_field, models.IntegerField):
                try:
                    filter_value = int(self.user_id)
                except (ValueError, TypeError):
                    print(f"Cannot convert user_id {self.user_id} to int for {model.__name__}.{field_name}")
                    return
            else:
                filter_value = self.user_id
        else:
            filter_value = self.user_id

        # Get related objects
        try:
            related_objects = model.objects.filter(**{field_name: filter_value})
            for obj in related_objects:
                self.backup_instance(obj)
        except DatabaseError as e:
            print(f"Error querying {model.__name__}.{field_name}: {str(e)}")
            raise

    def backup_instance(self, obj):
        model_name = obj._meta.model_name
        try:
            backup_model = apps.get_model('Backup', f'{model_name}_backup')
        except LookupError:
            return

        data = {}
        for field in obj._meta.fields:
            if isinstance(field, models.FileField):
                data[field.name] = self.backup_file(getattr(obj, field.name))
            elif field.name != 'id':
                data[field.name] = getattr(obj, field.name)

        data['original_id'] = obj.id
        data['user_id'] = self.user_id
        data['deleted_at'] = now()
        
        try:
            backup_model.objects.create(**data)
        except DatabaseError as e:
            print(f"Error creating backup for {model_name} instance {obj.id}: {str(e)}")
            raise

    def backup_file(self, file_field):
        if not file_field or not hasattr(file_field, 'path') or not os.path.exists(file_field.path):
            return None
        from django.conf import settings
        backup_folder = os.path.join(settings.MEDIA_ROOT, 'backup')
        os.makedirs(backup_folder, exist_ok=True)
        backup_path = os.path.join(backup_folder, os.path.basename(file_field.name))
        with open(file_field.path, 'rb') as src, open(backup_path, 'wb') as dst:
            dst.write(src.read())
        return f"backup/{os.path.basename(file_field.name)}"
    
    # ... (rest of the methods remain the same)

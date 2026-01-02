# Backup/dynamic_backup.py
import os
import shutil
from django.apps import apps
from django.conf import settings
from django.db import connection
from django.db.models import Model, FileField
from django.utils.timezone import now
import uuid


def backup_user_and_related_data(user_instance):
    user_id = user_instance.id
    timestamp = now().strftime("%Y%m%d%H%M%S")

    for model in apps.get_models():
        fields = model._meta.get_fields()
        user_fields = [
            f for f in fields
            if f.is_relation and hasattr(f, 'related_model') and f.related_model.__name__ == "MainUser"
        ]
        if not user_fields:
            continue

        for rel_field in user_fields:
            filter_kwargs = {f"{rel_field.name}": user_instance}
            related_qs = model.objects.filter(**filter_kwargs)

            if not related_qs.exists():
                continue

            # Backup table name
            backup_table = f"{model._meta.db_table}_backup_{timestamp}"

            # Create backup table
            create_table_like(model._meta.db_table, backup_table)

            # Insert data
            for obj in related_qs:
                values = get_model_data(obj)
                insert_into_table(backup_table, values)

    # Finally, backup the MainUser record itself
    backup_mainuser(user_instance, timestamp)


def get_model_data(obj):
    data = {}
    for field in obj._meta.fields:
        if isinstance(field, FileField):
            val = getattr(obj, field.name)
            data[field.name] = backup_file(val)
        else:
            data[field.name] = getattr(obj, field.name)
    return data


def backup_file(file_field):
    if not file_field:
        return None
    try:
        src_path = file_field.path
        if not os.path.exists(src_path):
            return None
        backup_dir = os.path.join(settings.MEDIA_ROOT, 'backup')
        os.makedirs(backup_dir, exist_ok=True)
        filename = f"{uuid.uuid4()}_{os.path.basename(file_field.name)}"
        dst_path = os.path.join(backup_dir, filename)
        shutil.copy2(src_path, dst_path)
        return f"backup/{filename}"
    except Exception as e:
        print(f"File backup error: {e}")
        return None


def create_table_like(original_table, backup_table):
    with connection.cursor() as cursor:
        cursor.execute(f"CREATE TABLE IF NOT EXISTS {backup_table} AS TABLE {original_table} WITH NO DATA;")


def insert_into_table(table_name, data: dict):
    keys = list(data.keys())
    values = [data[k] for k in keys]
    placeholders = ', '.join(['%s'] * len(values))
    columns = ', '.join(keys)
    with connection.cursor() as cursor:
        cursor.execute(
            f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})",
            values
        )


def backup_mainuser(user_instance, timestamp):
    from ServiceProvider.models import MainUser
    table_name = f"{MainUser._meta.db_table}_backup_{timestamp}"
    create_table_like(MainUser._meta.db_table, table_name)
    data = get_model_data(user_instance)
    insert_into_table(table_name, data)

from rest_framework import serializers
from SuperAdmin.models import SuperAdmin


class SuperAdminLoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True)

    class Meta:
        model = SuperAdmin
        fields = '__all__'


class DynamicTableColumnFetchSerializer(serializers.Serializer):
    table_name = serializers.CharField()
    columns = serializers.ListField(child=serializers.CharField())
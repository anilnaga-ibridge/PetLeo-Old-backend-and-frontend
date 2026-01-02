from rest_framework import serializers
from MainApp.models import BoardingBookingModel, BoarderList, CustomerModel, PetModel, BoardingServiceFacility

class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerModel
        fields = "__all__" # Include other necessary fields


class PetSerializer(serializers.ModelSerializer):
    class Meta:
        model = PetModel
        fields = "__all__"  # Include other necessary fields


class BoarderSerializer(serializers.ModelSerializer):
    class Meta:
        model = BoarderList
        fields = "__all__"  # Include other necessary fields


class BoardingBookingSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    customer = serializers.PrimaryKeyRelatedField(queryset=CustomerModel.objects.all())
    pet = serializers.PrimaryKeyRelatedField(queryset=PetModel.objects.all())
    boarder = serializers.PrimaryKeyRelatedField(queryset=BoarderList.objects.all())
    additionalFacilities = serializers.PrimaryKeyRelatedField(many=True, queryset=BoardingServiceFacility.objects.all(), required=False)
    dropOffDate = serializers.CharField(required=True)
    dropOffTime = serializers.CharField(required=True)
    pickupDate = serializers.CharField(required=True)
    pickupTime = serializers.CharField(required=True)
    updatedAt = serializers.DateTimeField(required=False)
    status = serializers.CharField(required=False)
    paymentStatus = serializers.CharField(required=False)
    price = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)
    dropAndPickupAddresses = serializers.CharField(required=True)
    additionalInfo = serializers.CharField(required=False, allow_null=True)
    createdAt = serializers.DateTimeField(required=False)

    class Meta:
        model = BoardingBookingModel
        fields = ['id', 'boarder', 'additionalFacility', 'customer', 'pet ', 'dropOffDate', 'dropOffTime',
                  'pickupDate', 'pickupTime', 'updatedAt', 'status', 'price', 'dropAndPickupAddresses',
                  'additionalInfo', 'createdAt', 'paymentStatus']

    def create(self, validated_data):
        return BoardingBookingModel.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.boarder = validated_data.get('boarder', instance.boarder)
        instance.customer = validated_data.get('customer', instance.customer)
        instance.pet = validated_data.get('pet', instance.pet)
        instance.dropOffDate = validated_data.get('dropOffDate', instance.dropOffDate)
        instance.dropOffTime = validated_data.get('dropOffTime', instance.dropOffTime)
        instance.pickupDate = validated_data.get('pickupDate', instance.pickupDate)
        instance.pickupTime = validated_data.get('pickupTime', instance.pickupTime)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.status = validated_data.get('status', instance.status)
        instance.paymentStatus = validated_data.get('paymentStatus', instance.paymentStatus)
        instance.price = validated_data.get('price', instance.price)
        instance.dropAndPickupAddresses = validated_data.get('dropAndPickupAddresses', instance.dropAndPickupAddresses)
        instance.additionalInfo = validated_data.get('additionalInfo', instance.additionalInfo)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)

        instance.save()
        return instance

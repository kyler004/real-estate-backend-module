from rest_framework import serializers
from .models import Property, Photo, Address

class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ["street_address", "city", "postal_code", "district", "latitude", "longitude"]

class PhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Photo
        fields = ["id", "file", "thumbnail", "is_primary", "order", "uploaded_at"]

class PropertyListSerializer(serializers.ModelSerializer):
    primary_photo = serializers.SerializerMethodField()
    address = AddressSerializer(read_only=True)

    class Meta:
        model = Property
        fields = ["id", "title", "type", "monthly_rent", "surface", "number_of_rooms", "address", "primary_photo", "furnished", "published_at", "status"]

    def get_primary_photo(self, obj):
        p = obj.photos.filter(is_primary=True).first()
        if not p:
            p = obj.photos.first()
        if p:
            return {"url": p.file.url, "thumbnailUrl": p.thumbnail.url if p.thumbnail else None}
        return None

class PropertyDetailSerializer(serializers.ModelSerializer):
    photos = PhotoSerializer(many=True, read_only=True)
    address = AddressSerializer()
    landlord = serializers.SerializerMethodField()

    class Meta:
        model = Property
        fields = "__all__"

    def get_landlord(self, obj):
        user = obj.landlord
        return {"id": user.id, "firstName": getattr(user, 'first_name', ''), "lastName": getattr(user, 'last_name', ''), "phone": getattr(user, 'phone', '')}
    
    def create(self, validated_data):
        address_data = validated_data.pop("address", None)
        if address_data:
            addr = Address.objects.create(**address_data)
            validated_data["address"] = addr
        return super().create(validated_data)

    def update(self, instance, validated_data):
        address_data = validated_data.pop("address", None)
        if address_data:
            if instance.address:
                for k, v in address_data.items():
                    setattr(instance.address, k, v)
                instance.address.save()
            else:
                instance.address = Address.objects.create(**address_data)
        return super().update(instance, validated_data)

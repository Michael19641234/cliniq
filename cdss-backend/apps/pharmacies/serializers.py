from rest_framework import serializers

from apps.pharmacies.models import Pharmacy


class PharmacySerializer(serializers.ModelSerializer):
    on_duty_today = serializers.SerializerMethodField()
    distance_km = serializers.SerializerMethodField()

    class Meta:
        model = Pharmacy
        fields = [
            "id",
            "name",
            "neighborhood",
            "address",
            "phone",
            "latitude",
            "longitude",
            "is_24h",
            "on_duty_today",
            "distance_km",
        ]
        read_only_fields = fields

    def get_on_duty_today(self, obj):
        return getattr(obj, "on_duty_today", None)

    def get_distance_km(self, obj):
        distance = getattr(obj, "distance_km", None)
        return round(distance, 2) if distance is not None else None

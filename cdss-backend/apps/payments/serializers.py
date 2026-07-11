from rest_framework import serializers

from apps.payments.models import Payment


class PaymentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ["id", "appointment", "provider", "phone_number", "amount_xaf", "status", "created_at", "completed_at"]
        read_only_fields = ["id", "status", "created_at", "completed_at"]

    def validate_amount_xaf(self, value):
        if value <= 0:
            raise serializers.ValidationError("amount_xaf must be positive.")
        return value


class PaymentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)

    class Meta:
        model = Payment
        fields = [
            "id",
            "appointment",
            "patient",
            "patient_name",
            "provider",
            "phone_number",
            "amount_xaf",
            "status",
            "created_at",
            "completed_at",
        ]
        read_only_fields = fields

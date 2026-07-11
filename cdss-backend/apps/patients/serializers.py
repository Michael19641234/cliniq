from rest_framework import serializers

from apps.patients.models import Patient


class PatientSerializer(serializers.ModelSerializer):
    age = serializers.SerializerMethodField()

    class Meta:
        model = Patient
        fields = [
            "id",
            "full_name",
            "date_of_birth",
            "gender",
            "chronic_conditions",
            "allergies",
            "medications",
            "assigned_doctor",
            "age",
            "is_primary",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "is_primary", "created_at", "updated_at"]

    def get_age(self, obj):
        from datetime import date

        today = date.today()
        dob = obj.date_of_birth
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

    def validate_full_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("full_name cannot be blank.")
        return value

    def validate_chronic_conditions(self, value):
        return self._validate_string_list(value, "chronic_conditions")

    def validate_allergies(self, value):
        return self._validate_string_list(value, "allergies")

    def validate_medications(self, value):
        return self._validate_string_list(value, "medications")

    @staticmethod
    def _validate_string_list(value, field_name):
        if not isinstance(value, list):
            raise serializers.ValidationError(f"{field_name} must be a list.")
        return value


class DependentCreateSerializer(serializers.ModelSerializer):
    """A logged-in PATIENT adding a family member (e.g. a child) they manage."""

    class Meta:
        model = Patient
        fields = ["id", "full_name", "date_of_birth", "gender"]
        read_only_fields = ["id"]

    def validate_full_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("full_name cannot be blank.")
        return value

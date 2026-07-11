from django.db import transaction
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.accounts.models import User
from apps.patients.models import Patient


class ClinIQTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["email"] = user.email
        token["role"] = user.role
        token["full_name"] = user.full_name
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data


class UserSerializer(serializers.ModelSerializer):
    patient_id = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "email", "full_name", "role", "created_at", "patient_id"]
        read_only_fields = ["id", "created_at", "patient_id"]

    def get_patient_id(self, obj):
        """Returns the primary (self) managed patient record, for backward
        compatibility -- an account may also manage dependents, listed via
        GET /api/patients/mine/."""
        primary = obj.patient_profiles.filter(is_primary=True).first()
        return primary.id if primary else None


class PatientRegistrationSerializer(serializers.Serializer):
    """Public self-registration for the PATIENT role: creates a User and its
    linked Patient record (full_name/date_of_birth/gender) in one step."""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    full_name = serializers.CharField(max_length=255)
    date_of_birth = serializers.DateField()
    gender = serializers.ChoiceField(choices=Patient.Gender.choices)

    def validate_email(self, value):
        value = value.lower()
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value

    @transaction.atomic
    def save(self):
        data = self.validated_data
        user = User.objects.create_user(
            email=data["email"],
            password=data["password"],
            full_name=data["full_name"],
            role=User.Role.PATIENT,
        )
        Patient.objects.create(
            full_name=data["full_name"],
            date_of_birth=data["date_of_birth"],
            gender=data["gender"],
            user=user,
            is_primary=True,
        )
        return user


class StaffCreateSerializer(serializers.ModelSerializer):
    """Admin-only creation of DOCTOR/NURSE accounts (see StaffListCreateView).
    Deliberately excludes ADMIN/PATIENT -- admins are provisioned outside the
    app (createsuperuser), patients self-register via PatientRegistrationSerializer."""

    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["id", "email", "password", "full_name", "role", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_role(self, value):
        if value not in (User.Role.DOCTOR, User.Role.NURSE):
            raise serializers.ValidationError("role must be DOCTOR or NURSE.")
        return value

    def validate_email(self, value):
        value = value.lower()
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

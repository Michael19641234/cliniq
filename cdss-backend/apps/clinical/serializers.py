from django.utils import timezone
from rest_framework import serializers

from apps.clinical.models import AuditLog, ClinicalRecord, Diagnosis, Prescription
from apps.clinical.triage import URGENCY_MESSAGES


class DiagnosisSerializer(serializers.ModelSerializer):
    class Meta:
        model = Diagnosis
        fields = [
            "id",
            "rank",
            "disease_label",
            "icd10_code",
            "probability_score",
            "shap_values",
            "treatment_pathway",
        ]
        read_only_fields = fields


class ClinicalRecordCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClinicalRecord
        fields = ["id", "patient", "symptoms", "lab_values", "vital_signs", "consultation_date"]
        read_only_fields = ["id", "consultation_date"]

    def validate_symptoms(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("symptoms must be a list of symptom identifiers.")
        return value

    def validate_lab_values(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("lab_values must be an object of {test_name: value}.")
        return value

    def validate_vital_signs(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("vital_signs must be an object of {vital_name: value}.")
        return value


class ClinicalRecordDetailSerializer(serializers.ModelSerializer):
    diagnoses = DiagnosisSerializer(many=True, read_only=True)
    audit_log_id = serializers.SerializerMethodField()
    urgency_message = serializers.SerializerMethodField()

    class Meta:
        model = ClinicalRecord
        fields = [
            "id",
            "patient",
            "doctor",
            "symptoms",
            "lab_values",
            "vital_signs",
            "consultation_date",
            "source",
            "urgency_level",
            "urgency_message",
            "diagnoses",
            "audit_log_id",
        ]
        read_only_fields = fields

    def get_audit_log_id(self, obj):
        return obj.audit_log.id if hasattr(obj, "audit_log") else None

    def get_urgency_message(self, obj):
        return URGENCY_MESSAGES.get(obj.urgency_level) if obj.urgency_level else None


class ClinicalRecordSummarySerializer(serializers.ModelSerializer):
    top_diagnosis_label = serializers.SerializerMethodField()

    class Meta:
        model = ClinicalRecord
        fields = [
            "id",
            "consultation_date",
            "source",
            "urgency_level",
            "symptoms",
            "top_diagnosis_label",
        ]
        read_only_fields = fields

    def get_top_diagnosis_label(self, obj):
        top = obj.diagnoses.order_by("rank").first()
        return top.disease_label if top else None


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = [
            "id",
            "record",
            "doctor",
            "top_diagnosis",
            "suggestion_accepted",
            "physician_notes",
            "decision_timestamp",
            "created_at",
        ]
        read_only_fields = ["id", "record", "doctor", "top_diagnosis", "created_at"]


class AuditLogUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = ["suggestion_accepted", "physician_notes", "decision_timestamp"]


class PrescriptionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prescription
        fields = [
            "id",
            "medications",
            "notes",
            "issued_at",
            "reminders_enabled",
            "reminder_times_per_day",
            "reminder_duration_days",
        ]
        read_only_fields = ["id", "issued_at"]

    def validate_medications(self, value):
        if not isinstance(value, list) or not value:
            raise serializers.ValidationError("medications must be a non-empty list.")
        for med in value:
            if not isinstance(med, dict) or not med.get("name"):
                raise serializers.ValidationError("Each medication needs at least a 'name'.")
        return value

    def validate(self, attrs):
        if attrs.get("reminders_enabled"):
            if not attrs.get("reminder_times_per_day") or not attrs.get("reminder_duration_days"):
                raise serializers.ValidationError(
                    "reminder_times_per_day and reminder_duration_days are required when reminders_enabled is true."
                )
        return attrs


class PrescriptionSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source="doctor.full_name", read_only=True)
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    next_reminder = serializers.SerializerMethodField()

    class Meta:
        model = Prescription
        fields = [
            "id",
            "record",
            "doctor",
            "doctor_name",
            "patient",
            "patient_name",
            "medications",
            "notes",
            "issued_at",
            "reminders_enabled",
            "reminder_times_per_day",
            "reminder_duration_days",
            "next_reminder",
        ]
        read_only_fields = fields

    def get_next_reminder(self, obj):
        if not obj.reminders_enabled:
            return None
        upcoming = obj.reminders.filter(sent=False, scheduled_for__gte=timezone.now()).order_by("scheduled_for").first()
        return upcoming.scheduled_for if upcoming else None


class AuditLogListSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="record.patient.full_name", read_only=True)
    doctor_email = serializers.CharField(source="doctor.email", read_only=True)
    top_diagnosis_label = serializers.CharField(source="top_diagnosis.disease_label", read_only=True)

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "record",
            "patient_name",
            "doctor_email",
            "top_diagnosis_label",
            "suggestion_accepted",
            "physician_notes",
            "decision_timestamp",
            "created_at",
        ]
        read_only_fields = fields

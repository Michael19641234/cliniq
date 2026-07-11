from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.patients.models import Patient


class ClinicalRecord(models.Model):
    class Source(models.TextChoices):
        CLINICIAN = "CLINICIAN", "Clinician"
        SELF_REPORTED = "SELF_REPORTED", "Self-reported"

    class Urgency(models.TextChoices):
        ROUTINE = "ROUTINE", "Routine"
        WITHIN_24H = "WITHIN_24H", "See a doctor within 24h"
        IMMEDIATE = "IMMEDIATE", "Seek care immediately"

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="clinical_records")
    doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="clinical_records"
    )
    symptoms = models.JSONField(default=list, blank=True)
    lab_values = models.JSONField(default=dict, blank=True)
    vital_signs = models.JSONField(default=dict, blank=True)
    consultation_date = models.DateTimeField(auto_now_add=True)
    source = models.CharField(max_length=16, choices=Source.choices, default=Source.CLINICIAN)
    urgency_level = models.CharField(max_length=16, choices=Urgency.choices, null=True, blank=True)

    def __str__(self):
        return f"Record #{self.pk} for {self.patient.full_name}"

    class Meta:
        ordering = ["-consultation_date"]


class Diagnosis(models.Model):
    record = models.ForeignKey(ClinicalRecord, on_delete=models.CASCADE, related_name="diagnoses")
    rank = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    disease_label = models.CharField(max_length=255)
    icd10_code = models.CharField(max_length=16)
    probability_score = models.FloatField()
    shap_values = models.JSONField(default=list, blank=True)
    treatment_pathway = models.TextField(blank=True)

    class Meta:
        ordering = ["rank"]
        constraints = [
            models.UniqueConstraint(fields=["record", "rank"], name="unique_rank_per_record"),
        ]

    def __str__(self):
        return f"#{self.rank} {self.disease_label} ({self.probability_score:.2f})"


class AuditLog(models.Model):
    record = models.OneToOneField(ClinicalRecord, on_delete=models.CASCADE, related_name="audit_log")
    doctor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="audit_logs")
    top_diagnosis = models.ForeignKey(
        Diagnosis, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    suggestion_accepted = models.BooleanField(null=True, blank=True)
    physician_notes = models.TextField(blank=True)
    decision_timestamp = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"AuditLog for record #{self.record_id}"


class Prescription(models.Model):
    record = models.ForeignKey(ClinicalRecord, on_delete=models.CASCADE, related_name="prescriptions")
    doctor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="prescriptions")
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="prescriptions")
    # [{"name": str, "dosage": str, "frequency": str, "duration": str, "instructions": str}, ...]
    medications = models.JSONField(default=list)
    notes = models.TextField(blank=True)
    issued_at = models.DateTimeField(auto_now_add=True)

    # Optional dose-reminder schedule. When enabled, concrete MedicationReminder
    # rows are generated once at issue time (see apps/clinical/reminders.py)
    # rather than computed on the fly from these fields.
    reminders_enabled = models.BooleanField(default=False)
    reminder_times_per_day = models.PositiveSmallIntegerField(null=True, blank=True)
    reminder_duration_days = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        ordering = ["-issued_at"]

    def __str__(self):
        return f"Prescription #{self.pk} for {self.patient.full_name}"


class MedicationReminder(models.Model):
    """A single concrete dose reminder, pre-generated for a prescription
    with reminders_enabled=True. A background job (apps/notifications/
    scheduler.py) sends these via the existing Web Push channel once due."""

    prescription = models.ForeignKey(Prescription, on_delete=models.CASCADE, related_name="reminders")
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="medication_reminders")
    medication_summary = models.CharField(max_length=255)
    scheduled_for = models.DateTimeField()
    sent = models.BooleanField(default=False)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["scheduled_for"]

    def __str__(self):
        return f"Reminder for {self.patient.full_name} at {self.scheduled_for}"

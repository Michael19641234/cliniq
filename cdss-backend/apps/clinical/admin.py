from django.contrib import admin

from apps.clinical.models import AuditLog, ClinicalRecord, Diagnosis


class DiagnosisInline(admin.TabularInline):
    model = Diagnosis
    extra = 0


@admin.register(ClinicalRecord)
class ClinicalRecordAdmin(admin.ModelAdmin):
    list_display = ["id", "patient", "doctor", "consultation_date"]
    inlines = [DiagnosisInline]


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ["id", "record", "doctor", "suggestion_accepted", "decision_timestamp"]
    list_filter = ["suggestion_accepted"]

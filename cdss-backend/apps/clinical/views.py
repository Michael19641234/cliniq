from django.db import transaction
from django.db.models import Count
from rest_framework import generics, status
from rest_framework.exceptions import APIException, PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.accounts.permissions import IsAdmin, IsClinicianOrPatientSelf, IsDoctorOrAdmin
from apps.appointments.models import Appointment
from apps.clinical.models import AuditLog, ClinicalRecord, Diagnosis, MedicationReminder, Prescription
from apps.clinical.reminders import generate_reminders
from apps.clinical.serializers import (
    AuditLogListSerializer,
    AuditLogSerializer,
    AuditLogUpdateSerializer,
    ClinicalRecordCreateSerializer,
    ClinicalRecordDetailSerializer,
    ClinicalRecordSummarySerializer,
    PrescriptionCreateSerializer,
    PrescriptionSerializer,
)
from apps.clinical.triage import compute_urgency
from apps.inference.client import InferenceServiceError, run_inference
from apps.notifications.push import notify
from apps.notifications.services import check_critical_labs
from apps.patients.models import Patient


class MLServiceUnavailable(APIException):
    status_code = status.HTTP_502_BAD_GATEWAY
    default_detail = "The diagnosis engine is temporarily unavailable."
    default_code = "ml_service_unavailable"


class ClinicalRecordCreateView(generics.CreateAPIView):
    queryset = ClinicalRecord.objects.all()
    serializer_class = ClinicalRecordCreateSerializer
    permission_classes = [IsClinicianOrPatientSelf]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        is_patient = request.user.role == User.Role.PATIENT
        save_kwargs = {}

        if is_patient:
            submitted_patient = serializer.validated_data.get("patient")
            if submitted_patient is None or submitted_patient.user_id != request.user.id:
                raise ValidationError("You may only submit a self-check for yourself or a family member you manage.")
            save_kwargs.update(
                doctor=None,
                lab_values={},
                source=ClinicalRecord.Source.SELF_REPORTED,
            )
        else:
            save_kwargs.update(doctor=request.user)

        with transaction.atomic():
            record = serializer.save(**save_kwargs)

            try:
                diagnoses = run_inference(record)
            except InferenceServiceError as exc:
                raise MLServiceUnavailable(str(exc)) from exc

            diagnosis_objs = []
            for entry in diagnoses:
                diagnosis_objs.append(
                    Diagnosis(
                        record=record,
                        rank=entry["rank"],
                        disease_label=entry["disease_label"],
                        icd10_code=entry["icd10_code"],
                        probability_score=entry["probability"],
                        shap_values=entry.get("shap_top5", []),
                        treatment_pathway=entry.get("treatment", ""),
                    )
                )
            Diagnosis.objects.bulk_create(diagnosis_objs)

            urgency_level, _ = compute_urgency(diagnoses, record.symptoms)
            record.urgency_level = urgency_level
            record.save(update_fields=["urgency_level"])

            if not is_patient:
                top_diagnosis = record.diagnoses.order_by("rank").first()
                AuditLog.objects.create(record=record, doctor=request.user, top_diagnosis=top_diagnosis)
                check_critical_labs(record)

        record.refresh_from_db()
        output = ClinicalRecordDetailSerializer(record)
        return Response(output.data, status=status.HTTP_201_CREATED)


class ClinicalRecordDetailView(generics.RetrieveAPIView):
    queryset = ClinicalRecord.objects.all()
    serializer_class = ClinicalRecordDetailSerializer


class ClinicalRecordHistoryView(generics.ListAPIView):
    """Doctors/nurses/admins can view any patient's history; a PATIENT may
    only view their own (enforced here, not just via permission_classes,
    since patient_id is a URL kwarg rather than a model instance)."""

    serializer_class = ClinicalRecordSummarySerializer

    def get_queryset(self):
        patient_id = self.kwargs["patient_id"]
        user = self.request.user
        if user.role == User.Role.PATIENT:
            if not Patient.objects.filter(id=patient_id, user=user).exists():
                raise PermissionDenied("You may only view the history of yourself or a family member you manage.")
        return ClinicalRecord.objects.filter(patient_id=patient_id).order_by("-consultation_date")


class PrescriptionCreateView(generics.CreateAPIView):
    """A doctor issues a prescription against one of their own clinician
    consultations. permission_classes reuses IsDoctorOrAdmin; ownership of
    the specific record is checked explicitly since it's a URL kwarg."""

    serializer_class = PrescriptionCreateSerializer
    permission_classes = [IsDoctorOrAdmin]

    def create(self, request, *args, **kwargs):
        record = generics.get_object_or_404(ClinicalRecord, pk=self.kwargs["record_id"])
        if request.user.role == User.Role.DOCTOR and record.doctor_id != request.user.id:
            raise PermissionDenied("You may only issue prescriptions for your own consultations.")

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        prescription = serializer.save(record=record, doctor=request.user, patient=record.patient)
        if prescription.reminders_enabled:
            MedicationReminder.objects.bulk_create(generate_reminders(prescription))
        return Response(PrescriptionSerializer(prescription).data, status=status.HTTP_201_CREATED)


class PrescriptionListView(generics.ListAPIView):
    """Role-scoped: a patient sees prescriptions for themself/dependents, a
    doctor sees the ones they issued, an admin sees all."""

    serializer_class = PrescriptionSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.PATIENT:
            return Prescription.objects.filter(patient__user=user)
        if user.role == User.Role.DOCTOR:
            return Prescription.objects.filter(doctor=user)
        return Prescription.objects.all()  # ADMIN


class AuditLogListView(generics.ListAPIView):
    queryset = AuditLog.objects.select_related("record__patient", "doctor", "top_diagnosis").order_by("-created_at")
    serializer_class = AuditLogListSerializer
    permission_classes = [IsAdmin]


class AuditLogDetailView(generics.RetrieveUpdateAPIView):
    queryset = AuditLog.objects.all()
    permission_classes = [IsDoctorOrAdmin]

    def get_serializer_class(self):
        if self.request.method == "PATCH":
            return AuditLogUpdateSerializer
        return AuditLogSerializer

    def update(self, request, *args, **kwargs):
        partial = True
        instance = self.get_object()
        was_undecided = instance.decision_timestamp is None
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        if was_undecided and instance.decision_timestamp:
            patient_user = instance.record.patient.user
            if patient_user:
                doctor_name = instance.doctor.full_name if instance.doctor else "your physician"
                notify(
                    patient_user,
                    title="Diagnosis ready",
                    body=f"Dr. {doctor_name} has reviewed your diagnosis. Tap to see the results.",
                    url=f"/self-check/{instance.record_id}",
                )

        return Response(AuditLogSerializer(instance).data)


class AnalyticsView(APIView):
    """Diagnosis trends, urgency-level breakdown, and appointment load.
    Role-scoped: a doctor sees only their own consultations/appointments,
    an admin sees system-wide totals."""

    permission_classes = [IsDoctorOrAdmin]

    def get(self, request):
        user = request.user
        records = ClinicalRecord.objects.all()
        appointments = Appointment.objects.all()
        if user.role == User.Role.DOCTOR:
            records = records.filter(doctor=user)
            appointments = appointments.filter(doctor=user)

        urgency_rows = (
            records.exclude(urgency_level__isnull=True).values("urgency_level").annotate(count=Count("id"))
        )
        urgency_breakdown = {row["urgency_level"]: row["count"] for row in urgency_rows}

        diagnosis_trends = list(
            Diagnosis.objects.filter(rank=1, record__in=records)
            .values("disease_label")
            .annotate(count=Count("id"))
            .order_by("-count")[:8]
        )

        appointment_rows = appointments.values("status").annotate(count=Count("id"))
        appointment_status_breakdown = {row["status"]: row["count"] for row in appointment_rows}

        return Response(
            {
                "total_records": records.count(),
                "urgency_breakdown": urgency_breakdown,
                "diagnosis_trends": diagnosis_trends,
                "appointment_status_breakdown": appointment_status_breakdown,
            }
        )

from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework import generics, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.accounts.permissions import IsAssignedDoctorOrAdmin, IsNurseReadOnly
from apps.patients.booklet import build_booklet_pdf
from apps.patients.models import Patient
from apps.patients.serializers import DependentCreateSerializer, PatientSerializer


class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.all().order_by("full_name")
    serializer_class = PatientSerializer
    permission_classes = [IsNurseReadOnly, IsAssignedDoctorOrAdmin]


class MyPatientsView(generics.ListAPIView):
    """A logged-in PATIENT's own managed records: themself (is_primary) plus
    any dependents they've added -- powers the "Who is this for?" switcher."""

    serializer_class = PatientSerializer

    def get_queryset(self):
        if self.request.user.role != User.Role.PATIENT:
            raise PermissionDenied("Only patient accounts manage a family list.")
        return Patient.objects.filter(user=self.request.user).order_by("-is_primary", "full_name")


class DependentCreateView(generics.CreateAPIView):
    serializer_class = DependentCreateSerializer

    def perform_create(self, serializer):
        if self.request.user.role != User.Role.PATIENT:
            raise PermissionDenied("Only patient accounts can add family members.")
        serializer.save(user=self.request.user, is_primary=False)


class MedicalBookletView(APIView):
    """Downloadable PDF summary of a patient's clinical record and
    prescription history. A PATIENT may only pull their own or a managed
    dependent's booklet; doctors/nurses/admins may pull any patient's,
    matching the existing access rule in ClinicalRecordHistoryView."""

    def get(self, request, patient_id):
        patient = get_object_or_404(Patient, pk=patient_id)
        if request.user.role == User.Role.PATIENT and patient.user_id != request.user.id:
            raise PermissionDenied("You may only download the booklet for yourself or a family member you manage.")

        pdf_bytes = build_booklet_pdf(patient)
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        filename = f"cliniq-booklet-{patient.full_name.replace(' ', '_').lower()}.pdf"
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView

from apps.patients.fhir_adapter import build_condition_resource, build_observation_resources, build_patient_resource
from apps.patients.models import Patient


class PatientFHIRView(APIView):
    def get(self, request, patient_id):
        patient = get_object_or_404(Patient, pk=patient_id)
        resource = build_patient_resource(patient)
        return JsonResponse(resource.dict(exclude_none=True))


class PatientObservationFHIRView(APIView):
    def get(self, request, patient_id):
        patient = get_object_or_404(Patient, pk=patient_id)
        resources = build_observation_resources(patient)
        return JsonResponse(
            {
                "resourceType": "Bundle",
                "type": "collection",
                "entry": [{"resource": r.dict(exclude_none=True)} for r in resources],
            }
        )


class PatientConditionFHIRView(APIView):
    def get(self, request, patient_id):
        patient = get_object_or_404(Patient, pk=patient_id)
        resource = build_condition_resource(patient)
        if resource is None:
            return JsonResponse({"detail": "No diagnosis on record for this patient."}, status=404)
        return JsonResponse(resource.dict(exclude_none=True))

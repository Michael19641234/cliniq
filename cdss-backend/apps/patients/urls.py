from django.urls import path
from rest_framework.routers import DefaultRouter

from apps.patients.fhir_views import PatientConditionFHIRView, PatientFHIRView, PatientObservationFHIRView
from apps.patients.views import DependentCreateView, MedicalBookletView, MyPatientsView, PatientViewSet

router = DefaultRouter()
router.register("patients", PatientViewSet, basename="patient")

urlpatterns = [
    # Must come before router.urls: otherwise the router's
    # patients/(?P<pk>...)/ pattern would swallow "mine"/"dependents" as a pk.
    path("patients/mine/", MyPatientsView.as_view(), name="patient-mine"),
    path("patients/dependents/", DependentCreateView.as_view(), name="patient-dependent-create"),
    path("patients/<int:patient_id>/booklet/", MedicalBookletView.as_view(), name="patient-booklet"),
    path("fhir/Patient/<int:patient_id>/", PatientFHIRView.as_view(), name="fhir-patient"),
    path(
        "fhir/Patient/<int:patient_id>/Observation/",
        PatientObservationFHIRView.as_view(),
        name="fhir-patient-observation",
    ),
    path(
        "fhir/Patient/<int:patient_id>/Condition/",
        PatientConditionFHIRView.as_view(),
        name="fhir-patient-condition",
    ),
] + router.urls

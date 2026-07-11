from django.urls import path

from apps.clinical.views import (
    AnalyticsView,
    AuditLogDetailView,
    AuditLogListView,
    ClinicalRecordCreateView,
    ClinicalRecordDetailView,
    ClinicalRecordHistoryView,
    PrescriptionCreateView,
    PrescriptionListView,
)

urlpatterns = [
    path("clinical/analytics/", AnalyticsView.as_view(), name="clinical-analytics"),
    path("clinical/records/", ClinicalRecordCreateView.as_view(), name="clinical-record-create"),
    path("clinical/records/<int:pk>/", ClinicalRecordDetailView.as_view(), name="clinical-record-detail"),
    path(
        "clinical/records/<int:record_id>/prescriptions/",
        PrescriptionCreateView.as_view(),
        name="prescription-create",
    ),
    path("prescriptions/", PrescriptionListView.as_view(), name="prescription-list"),
    path("audit/", AuditLogListView.as_view(), name="audit-list"),
    path("audit/<int:pk>/", AuditLogDetailView.as_view(), name="audit-detail"),
    path("patients/<int:patient_id>/records/", ClinicalRecordHistoryView.as_view(), name="patient-record-history"),
]

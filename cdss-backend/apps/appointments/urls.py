from django.urls import path

from apps.appointments.views import (
    AppointmentDetailUpdateView,
    AppointmentListCreateView,
    ChatMessageListCreateView,
    DoctorAvailabilityDeleteView,
    DoctorAvailabilityListCreateView,
    DoctorSlotsView,
    VideoCallStartView,
)

urlpatterns = [
    path("appointments/", AppointmentListCreateView.as_view(), name="appointment-list-create"),
    path("appointments/<int:pk>/", AppointmentDetailUpdateView.as_view(), name="appointment-status-update"),
    path("appointments/<int:appointment_id>/messages/", ChatMessageListCreateView.as_view(), name="appointment-messages"),
    path("appointments/<int:pk>/video-call/", VideoCallStartView.as_view(), name="appointment-video-call-start"),
    path(
        "doctors/<int:doctor_id>/availability/",
        DoctorAvailabilityListCreateView.as_view(),
        name="doctor-availability-list-create",
    ),
    path("availability/<int:pk>/", DoctorAvailabilityDeleteView.as_view(), name="doctor-availability-delete"),
    path("doctors/<int:doctor_id>/slots/", DoctorSlotsView.as_view(), name="doctor-slots"),
]

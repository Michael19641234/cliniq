from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.appointments.models import Appointment, ChatMessage, DoctorAvailability
from apps.appointments.serializers import (
    AppointmentCreateSerializer,
    AppointmentSerializer,
    AppointmentStatusUpdateSerializer,
    ChatMessageSerializer,
    DoctorAvailabilitySerializer,
)
from apps.appointments.slots import compute_open_slots
from apps.notifications.push import notify
from apps.patients.models import Patient


def _owns_patient(user, patient_id):
    return Patient.objects.filter(id=patient_id, user=user).exists()


def _assert_can_access_appointment(user, appointment):
    is_doctor = user.role == User.Role.DOCTOR and appointment.doctor_id == user.id
    is_patient = user.role == User.Role.PATIENT and _owns_patient(user, appointment.patient_id)
    is_admin = user.role == User.Role.ADMIN
    if not (is_doctor or is_patient or is_admin):
        raise PermissionDenied("You do not have access to this appointment.")


class AppointmentListCreateView(generics.ListCreateAPIView):
    def get_serializer_class(self):
        return AppointmentCreateSerializer if self.request.method == "POST" else AppointmentSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.PATIENT:
            return Appointment.objects.filter(patient__user=user)
        if user.role == User.Role.DOCTOR:
            return Appointment.objects.filter(doctor=user)
        return Appointment.objects.all()  # ADMIN

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        save_kwargs = {}
        if request.user.role == User.Role.PATIENT:
            submitted_patient = serializer.validated_data.get("patient")
            if submitted_patient is None or submitted_patient.user_id != request.user.id:
                raise ValidationError("You may only book for yourself or a family member you manage.")
        elif request.user.role not in (User.Role.DOCTOR, User.Role.ADMIN):
            raise PermissionDenied("Only patients, doctors, or admins can request appointments.")

        doctor = serializer.validated_data["doctor"]
        requested_datetime = serializer.validated_data["requested_datetime"]
        availability_qs = DoctorAvailability.objects.filter(doctor=doctor)
        if availability_qs.exists():
            open_slots = _open_slots_for(doctor, requested_datetime.date(), availability_qs)
            if requested_datetime not in open_slots:
                raise ValidationError("That time is no longer available. Please pick another slot.")
            save_kwargs["status"] = Appointment.Status.ACCEPTED

        appointment = serializer.save(**save_kwargs)
        return Response(AppointmentSerializer(appointment).data, status=status.HTTP_201_CREATED)


def _open_slots_for(doctor, for_date, availability_qs):
    booked = Appointment.objects.filter(
        doctor=doctor,
        requested_datetime__date=for_date,
        status__in=[Appointment.Status.PENDING, Appointment.Status.ACCEPTED],
    ).values_list("requested_datetime", flat=True)
    return compute_open_slots(for_date, availability_qs, booked)


class AppointmentDetailUpdateView(generics.RetrieveUpdateAPIView):
    queryset = Appointment.objects.all()

    def get_serializer_class(self):
        return AppointmentStatusUpdateSerializer if self.request.method == "PATCH" else AppointmentSerializer

    def get_object(self):
        appointment = get_object_or_404(Appointment, pk=self.kwargs["pk"])
        _assert_can_access_appointment(self.request.user, appointment)
        return appointment

    def patch(self, request, *args, **kwargs):
        appointment = self.get_object()
        user = request.user
        new_status = request.data.get("status")

        is_doctor = user.role == User.Role.DOCTOR and appointment.doctor_id == user.id
        is_patient = user.role == User.Role.PATIENT and _owns_patient(user, appointment.patient_id)
        is_admin = user.role == User.Role.ADMIN

        if is_doctor and new_status in (Appointment.Status.ACCEPTED, Appointment.Status.DECLINED):
            pass
        elif is_patient and new_status == Appointment.Status.CANCELLED and appointment.status == Appointment.Status.PENDING:
            pass
        elif is_admin:
            pass
        else:
            raise PermissionDenied("You are not allowed to make this status change.")

        serializer = AppointmentStatusUpdateSerializer(appointment, data={"status": new_status}, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        if is_doctor and appointment.patient.user_id and new_status in (
            Appointment.Status.ACCEPTED,
            Appointment.Status.DECLINED,
        ):
            notify(
                appointment.patient.user,
                title="Appointment update",
                body=f"Your appointment with Dr. {appointment.doctor.full_name} was {new_status.lower()}.",
                url=f"/appointments/{appointment.id}",
            )

        return Response(AppointmentSerializer(appointment).data)


class ChatMessageListCreateView(generics.ListCreateAPIView):
    serializer_class = ChatMessageSerializer

    def get_queryset(self):
        appointment = get_object_or_404(Appointment, pk=self.kwargs["appointment_id"])
        _assert_can_access_appointment(self.request.user, appointment)
        return ChatMessage.objects.filter(appointment=appointment)

    def perform_create(self, serializer):
        appointment = get_object_or_404(Appointment, pk=self.kwargs["appointment_id"])
        _assert_can_access_appointment(self.request.user, appointment)
        message = serializer.save(appointment=appointment, sender=self.request.user)

        recipient = appointment.doctor if self.request.user.id == appointment.patient.user_id else appointment.patient.user
        if recipient:
            notify(
                recipient,
                title=f"New message from {self.request.user.full_name}",
                body=message.body,
                url=f"/appointments/{appointment.id}",
            )


class VideoCallStartView(APIView):
    """POST /appointments/<id>/video-call/ -- notifies the other party
    (doctor<->patient) that the caller has joined the video consultation.
    Purely a push-notification trigger; the video call itself is a
    client-side Jitsi room the backend never mediates."""

    def post(self, request, pk):
        appointment = get_object_or_404(Appointment, pk=pk)
        _assert_can_access_appointment(request.user, appointment)

        is_patient_caller = request.user.id == appointment.patient.user_id
        recipient = appointment.doctor if is_patient_caller else appointment.patient.user
        if recipient:
            notify(
                recipient,
                title="Video call started",
                body=f"{request.user.full_name} has joined the video consultation. Tap to join.",
                url=f"/appointments/{appointment.id}",
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class DoctorAvailabilityListCreateView(generics.ListCreateAPIView):
    """A doctor manages their own recurring weekly availability. GET is
    scoped to the requesting doctor via the doctor_id URL kwarg (any
    authenticated user may view a doctor's public availability windows;
    only that doctor may create their own)."""

    serializer_class = DoctorAvailabilitySerializer

    def get_queryset(self):
        return DoctorAvailability.objects.filter(doctor_id=self.kwargs["doctor_id"])

    def perform_create(self, serializer):
        if self.request.user.role != User.Role.DOCTOR or self.request.user.id != self.kwargs["doctor_id"]:
            raise PermissionDenied("You may only manage your own availability.")
        serializer.save(doctor=self.request.user)


class DoctorAvailabilityDeleteView(generics.DestroyAPIView):
    queryset = DoctorAvailability.objects.all()

    def get_object(self):
        window = get_object_or_404(DoctorAvailability, pk=self.kwargs["pk"])
        if self.request.user.id != window.doctor_id:
            raise PermissionDenied("You may only manage your own availability.")
        return window


class DoctorSlotsView(APIView):
    """GET /api/doctors/<id>/slots/?date=YYYY-MM-DD -- open booking slots for
    that day, computed from the doctor's DoctorAvailability minus existing
    bookings. Empty list if the doctor hasn't configured a calendar (the
    frontend falls back to the freeform request+accept flow in that case)."""

    def get(self, request, doctor_id):
        date_str = request.query_params.get("date")
        if not date_str:
            raise ValidationError("date query param (YYYY-MM-DD) is required.")
        from datetime import date

        try:
            for_date = date.fromisoformat(date_str)
        except ValueError as exc:
            raise ValidationError("date must be in YYYY-MM-DD format.") from exc

        availability_qs = DoctorAvailability.objects.filter(doctor_id=doctor_id)
        slots = _open_slots_for(doctor_id, for_date, availability_qs) if availability_qs.exists() else []
        return Response({"slots": [s.isoformat() for s in slots]})

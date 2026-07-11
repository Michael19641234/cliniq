import secrets

from django.conf import settings
from django.db import models

from apps.clinical.models import ClinicalRecord
from apps.patients.models import Patient


def _generate_room_slug():
    return secrets.token_urlsafe(12)


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        ACCEPTED = "ACCEPTED", "Accepted"
        DECLINED = "DECLINED", "Declined"
        CANCELLED = "CANCELLED", "Cancelled"

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="appointments")
    doctor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="appointment_requests")
    requested_datetime = models.DateTimeField()
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    source_record = models.ForeignKey(
        ClinicalRecord, on_delete=models.SET_NULL, null=True, blank=True, related_name="appointments"
    )
    # Unguessable Jitsi Meet room name (meet.jit.si/<slug>) -- random rather
    # than derived from the appointment id so rooms can't be enumerated.
    video_room_slug = models.CharField(max_length=32, default=_generate_room_slug, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-requested_datetime"]

    def __str__(self):
        return f"Appointment #{self.pk}: {self.patient.full_name} with {self.doctor.full_name} ({self.status})"


class ChatMessage(models.Model):
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Message #{self.pk} on appointment #{self.appointment_id}"


class DoctorAvailability(models.Model):
    """A recurring weekly window a doctor is bookable in. If a doctor has no
    availability rows, booking falls back to the freeform request+accept
    flow (see AppointmentListCreateView) -- this is additive, not required."""

    class Weekday(models.IntegerChoices):
        MONDAY = 0, "Monday"
        TUESDAY = 1, "Tuesday"
        WEDNESDAY = 2, "Wednesday"
        THURSDAY = 3, "Thursday"
        FRIDAY = 4, "Friday"
        SATURDAY = 5, "Saturday"
        SUNDAY = 6, "Sunday"

    doctor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="availability_windows")
    weekday = models.IntegerField(choices=Weekday.choices)
    start_time = models.TimeField()
    end_time = models.TimeField()
    slot_minutes = models.PositiveSmallIntegerField(default=30)

    class Meta:
        ordering = ["weekday", "start_time"]
        verbose_name_plural = "doctor availability"

    def __str__(self):
        return f"{self.doctor.full_name}: {self.get_weekday_display()} {self.start_time}-{self.end_time}"

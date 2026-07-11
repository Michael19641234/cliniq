from django.contrib import admin

from apps.appointments.models import Appointment, ChatMessage, DoctorAvailability


class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ["id", "patient", "doctor", "requested_datetime", "status"]
    list_filter = ["status"]
    inlines = [ChatMessageInline]


@admin.register(DoctorAvailability)
class DoctorAvailabilityAdmin(admin.ModelAdmin):
    list_display = ["doctor", "weekday", "start_time", "end_time", "slot_minutes"]
    list_filter = ["weekday"]

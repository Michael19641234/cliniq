from rest_framework import serializers

from apps.appointments.models import Appointment, ChatMessage, DoctorAvailability


class AppointmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ["id", "patient", "doctor", "requested_datetime", "reason", "source_record", "status", "created_at"]
        read_only_fields = ["id", "status", "created_at"]


class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    doctor_name = serializers.CharField(source="doctor.full_name", read_only=True)

    class Meta:
        model = Appointment
        fields = [
            "id",
            "patient",
            "patient_name",
            "doctor",
            "doctor_name",
            "requested_datetime",
            "reason",
            "status",
            "source_record",
            "video_room_slug",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class AppointmentStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ["status"]


class ChatMessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source="sender.full_name", read_only=True)
    sender_role = serializers.CharField(source="sender.role", read_only=True)

    class Meta:
        model = ChatMessage
        fields = ["id", "appointment", "sender", "sender_name", "sender_role", "body", "created_at"]
        read_only_fields = ["id", "appointment", "sender", "sender_name", "sender_role", "created_at"]

    def validate_body(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Message cannot be empty.")
        return value


class DoctorAvailabilitySerializer(serializers.ModelSerializer):
    weekday_display = serializers.CharField(source="get_weekday_display", read_only=True)

    class Meta:
        model = DoctorAvailability
        fields = ["id", "doctor", "weekday", "weekday_display", "start_time", "end_time", "slot_minutes"]
        read_only_fields = ["id", "doctor", "weekday_display"]

    def validate(self, attrs):
        if attrs["start_time"] >= attrs["end_time"]:
            raise serializers.ValidationError("start_time must be before end_time.")
        return attrs


class OpenSlotSerializer(serializers.Serializer):
    datetime = serializers.DateTimeField()

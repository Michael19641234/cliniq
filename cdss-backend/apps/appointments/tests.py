from datetime import date, datetime, time, timedelta
from unittest.mock import patch

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.appointments.models import Appointment, DoctorAvailability
from apps.notifications.models import Notification
from apps.patients.models import Patient


class AppointmentCreationTests(APITestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.other_doctor = User.objects.create_user(email="doc2@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient_user = User.objects.create_user(email="p@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.patient = Patient.objects.create(
            full_name="Amara Okafor", date_of_birth=date(1995, 6, 1), gender="FEMALE", user=self.patient_user
        )
        self.other_patient = Patient.objects.create(full_name="Someone Else", date_of_birth=date(1990, 1, 1), gender="MALE")
        self.requested_time = timezone.now() + timedelta(days=1)

    def test_patient_cannot_book_for_a_patient_they_dont_manage(self):
        self.client.force_authenticate(user=self.patient_user)
        url = reverse("appointment-list-create")
        payload = {
            "patient": self.other_patient.id,  # not a family member they manage
            "doctor": self.doctor.id,
            "requested_datetime": self.requested_time.isoformat(),
            "reason": "Severe diarrhea and vomiting since this morning",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(Appointment.objects.exists())

    def test_patient_can_book_for_self(self):
        self.client.force_authenticate(user=self.patient_user)
        url = reverse("appointment-list-create")
        payload = {
            "patient": self.patient.id,
            "doctor": self.doctor.id,
            "requested_datetime": self.requested_time.isoformat(),
            "reason": "Severe diarrhea and vomiting since this morning",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        appointment = Appointment.objects.get()
        self.assertEqual(appointment.patient_id, self.patient.id)
        self.assertEqual(appointment.status, Appointment.Status.PENDING)

    def test_patient_can_book_for_a_dependent_they_manage(self):
        dependent = Patient.objects.create(
            full_name="Little Kid", date_of_birth=date(2020, 1, 1), gender="MALE", user=self.patient_user
        )
        self.client.force_authenticate(user=self.patient_user)
        url = reverse("appointment-list-create")
        payload = {
            "patient": dependent.id,
            "doctor": self.doctor.id,
            "requested_datetime": self.requested_time.isoformat(),
            "reason": "Fever for two days",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_patient_only_sees_own_appointments(self):
        Appointment.objects.create(patient=self.patient, doctor=self.doctor, requested_datetime=self.requested_time)
        Appointment.objects.create(patient=self.other_patient, doctor=self.doctor, requested_datetime=self.requested_time)

        self.client.force_authenticate(user=self.patient_user)
        response = self.client.get(reverse("appointment-list-create"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_doctor_only_sees_their_own_appointment_requests(self):
        Appointment.objects.create(patient=self.patient, doctor=self.doctor, requested_datetime=self.requested_time)
        Appointment.objects.create(patient=self.patient, doctor=self.other_doctor, requested_datetime=self.requested_time)

        self.client.force_authenticate(user=self.doctor)
        response = self.client.get(reverse("appointment-list-create"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)


class AppointmentStatusUpdateTests(APITestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.other_doctor = User.objects.create_user(email="doc2@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient_user = User.objects.create_user(email="p@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.patient = Patient.objects.create(
            full_name="Amara Okafor", date_of_birth=date(1995, 6, 1), gender="FEMALE", user=self.patient_user
        )
        self.appointment = Appointment.objects.create(
            patient=self.patient, doctor=self.doctor, requested_datetime=timezone.now() + timedelta(days=1)
        )

    def test_doctor_can_accept_own_appointment(self):
        self.client.force_authenticate(user=self.doctor)
        url = reverse("appointment-status-update", args=[self.appointment.id])
        response = self.client.patch(url, {"status": "ACCEPTED"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.status, Appointment.Status.ACCEPTED)

    def test_accepting_appointment_creates_in_app_notification(self):
        self.client.force_authenticate(user=self.doctor)
        url = reverse("appointment-status-update", args=[self.appointment.id])
        self.client.patch(url, {"status": "ACCEPTED"}, format="json")
        notification = Notification.objects.get(recipient=self.patient_user)
        self.assertIn("Appointment update", notification.message)
        self.assertEqual(notification.url, f"/appointments/{self.appointment.id}")

    def test_owning_patient_and_doctor_can_view_appointment_detail(self):
        url = reverse("appointment-status-update", args=[self.appointment.id])
        self.client.force_authenticate(user=self.doctor)
        self.assertEqual(self.client.get(url).status_code, status.HTTP_200_OK)
        self.client.force_authenticate(user=self.patient_user)
        self.assertEqual(self.client.get(url).status_code, status.HTTP_200_OK)

    def test_unrelated_user_cannot_view_appointment_detail(self):
        self.client.force_authenticate(user=self.other_doctor)
        url = reverse("appointment-status-update", args=[self.appointment.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_doctor_cannot_change_someone_elses_appointment(self):
        self.client.force_authenticate(user=self.other_doctor)
        url = reverse("appointment-status-update", args=[self.appointment.id])
        response = self.client.patch(url, {"status": "ACCEPTED"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_patient_can_cancel_own_pending_appointment(self):
        self.client.force_authenticate(user=self.patient_user)
        url = reverse("appointment-status-update", args=[self.appointment.id])
        response = self.client.patch(url, {"status": "CANCELLED"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_patient_cannot_accept_appointment(self):
        self.client.force_authenticate(user=self.patient_user)
        url = reverse("appointment-status-update", args=[self.appointment.id])
        response = self.client.patch(url, {"status": "ACCEPTED"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_patient_cannot_cancel_already_accepted_appointment(self):
        self.appointment.status = Appointment.Status.ACCEPTED
        self.appointment.save()
        self.client.force_authenticate(user=self.patient_user)
        url = reverse("appointment-status-update", args=[self.appointment.id])
        response = self.client.patch(url, {"status": "CANCELLED"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class ChatMessageTests(APITestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.stranger_doctor = User.objects.create_user(email="doc2@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient_user = User.objects.create_user(email="p@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.patient = Patient.objects.create(
            full_name="Amara Okafor", date_of_birth=date(1995, 6, 1), gender="FEMALE", user=self.patient_user
        )
        self.appointment = Appointment.objects.create(
            patient=self.patient, doctor=self.doctor, requested_datetime=timezone.now() + timedelta(days=1)
        )
        self.url = reverse("appointment-messages", args=[self.appointment.id])

    def test_patient_can_send_and_read_messages(self):
        self.client.force_authenticate(user=self.patient_user)
        response = self.client.post(self.url, {"body": "I have severe diarrhea since this morning"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        response = self.client.get(self.url)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["sender_role"], "PATIENT")

    def test_doctor_can_reply(self):
        self.client.force_authenticate(user=self.doctor)
        response = self.client.post(self.url, {"body": "Are you able to keep fluids down?"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_unrelated_doctor_cannot_access_chat(self):
        self.client.force_authenticate(user=self.stranger_doctor)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_empty_message_rejected(self):
        self.client.force_authenticate(user=self.patient_user)
        response = self.client.post(self.url, {"body": "   "}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_sending_message_creates_in_app_notification_for_recipient(self):
        self.client.force_authenticate(user=self.patient_user)
        self.client.post(self.url, {"body": "I have severe diarrhea since this morning"}, format="json")
        notification = Notification.objects.get(recipient=self.doctor)
        self.assertIn("I have severe diarrhea since this morning", notification.message)
        self.assertEqual(notification.url, f"/appointments/{self.appointment.id}")


class VideoCallStartTests(APITestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.stranger_doctor = User.objects.create_user(email="doc2@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient_user = User.objects.create_user(email="p@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.patient = Patient.objects.create(
            full_name="Amara Okafor", date_of_birth=date(1995, 6, 1), gender="FEMALE", user=self.patient_user
        )
        self.appointment = Appointment.objects.create(
            patient=self.patient, doctor=self.doctor, requested_datetime=timezone.now() + timedelta(days=1)
        )
        self.url = reverse("appointment-video-call-start", args=[self.appointment.id])

    @patch("apps.appointments.views.notify")
    def test_doctor_joining_notifies_patient(self, mock_notify):
        self.client.force_authenticate(user=self.doctor)
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        mock_notify.assert_called_once()
        self.assertEqual(mock_notify.call_args.args[0], self.patient_user)
        self.assertEqual(mock_notify.call_args.kwargs["url"], f"/appointments/{self.appointment.id}")

    @patch("apps.appointments.views.notify")
    def test_patient_joining_notifies_doctor(self, mock_notify):
        self.client.force_authenticate(user=self.patient_user)
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        mock_notify.assert_called_once()
        self.assertEqual(mock_notify.call_args.args[0], self.doctor)

    @patch("apps.appointments.views.notify")
    def test_unrelated_doctor_cannot_trigger_notification(self, mock_notify):
        self.client.force_authenticate(user=self.stranger_doctor)
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        mock_notify.assert_not_called()

    def test_joining_creates_in_app_notification_for_recipient(self):
        self.client.force_authenticate(user=self.doctor)
        self.client.post(self.url)
        notification = Notification.objects.get(recipient=self.patient_user)
        self.assertEqual(notification.url, f"/appointments/{self.appointment.id}")
        self.assertIn("Video call started", notification.message)


class DoctorAvailabilityTests(APITestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.other_doctor = User.objects.create_user(email="doc2@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient_user = User.objects.create_user(email="p@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.patient = Patient.objects.create(
            full_name="Amara Okafor", date_of_birth=date(1995, 6, 1), gender="FEMALE", user=self.patient_user
        )
        self.tomorrow = (timezone.now() + timedelta(days=1)).date()

    def test_doctor_can_create_availability(self):
        self.client.force_authenticate(user=self.doctor)
        url = reverse("doctor-availability-list-create", args=[self.doctor.id])
        payload = {"weekday": self.tomorrow.weekday(), "start_time": "09:00", "end_time": "12:00", "slot_minutes": 30}
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_cannot_create_availability_for_another_doctor(self):
        self.client.force_authenticate(user=self.other_doctor)
        url = reverse("doctor-availability-list-create", args=[self.doctor.id])
        payload = {"weekday": 0, "start_time": "09:00", "end_time": "12:00"}
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_slots_empty_when_no_availability_configured(self):
        self.client.force_authenticate(user=self.patient_user)
        url = reverse("doctor-slots", args=[self.doctor.id]) + f"?date={self.tomorrow.isoformat()}"
        response = self.client.get(url)
        self.assertEqual(response.data["slots"], [])

    def test_slots_returned_after_availability_configured(self):
        DoctorAvailability.objects.create(
            doctor=self.doctor, weekday=self.tomorrow.weekday(),
            start_time="09:00", end_time="10:00", slot_minutes=30,
        )
        self.client.force_authenticate(user=self.patient_user)
        url = reverse("doctor-slots", args=[self.doctor.id]) + f"?date={self.tomorrow.isoformat()}"
        response = self.client.get(url)
        self.assertEqual(len(response.data["slots"]), 2)  # 09:00 and 09:30

    def test_booking_a_real_slot_auto_accepts(self):
        DoctorAvailability.objects.create(
            doctor=self.doctor, weekday=self.tomorrow.weekday(),
            start_time="09:00", end_time="10:00", slot_minutes=30,
        )
        slot_dt = timezone.make_aware(datetime.combine(self.tomorrow, time(9, 0)))
        self.client.force_authenticate(user=self.patient_user)
        url = reverse("appointment-list-create")
        payload = {
            "patient": self.patient.id, "doctor": self.doctor.id,
            "requested_datetime": slot_dt.isoformat(), "reason": "checkup",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], Appointment.Status.ACCEPTED)

    def test_double_booking_the_same_slot_is_rejected(self):
        DoctorAvailability.objects.create(
            doctor=self.doctor, weekday=self.tomorrow.weekday(),
            start_time="09:00", end_time="10:00", slot_minutes=30,
        )
        slot_dt = timezone.make_aware(datetime.combine(self.tomorrow, time(9, 0)))
        Appointment.objects.create(
            patient=self.patient, doctor=self.doctor, requested_datetime=slot_dt, status=Appointment.Status.ACCEPTED
        )

        self.client.force_authenticate(user=self.patient_user)
        url = reverse("appointment-list-create")
        payload = {
            "patient": self.patient.id, "doctor": self.doctor.id,
            "requested_datetime": slot_dt.isoformat(), "reason": "checkup",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

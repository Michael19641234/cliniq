from datetime import date, timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.appointments.models import Appointment
from apps.patients.models import Patient
from apps.payments.models import Payment


class PaymentSimulationTests(APITestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient_user = User.objects.create_user(email="p@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.patient = Patient.objects.create(
            full_name="Amara Okafor", date_of_birth=date(1995, 6, 1), gender="FEMALE", user=self.patient_user
        )
        self.other_patient_user = User.objects.create_user(email="o@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.other_patient = Patient.objects.create(
            full_name="Someone Else", date_of_birth=date(1990, 1, 1), gender="MALE", user=self.other_patient_user
        )
        self.appointment = Appointment.objects.create(
            patient=self.patient, doctor=self.doctor, requested_datetime=timezone.now() + timedelta(days=1)
        )

    def test_patient_can_pay_for_own_appointment(self):
        self.client.force_authenticate(user=self.patient_user)
        url = reverse("payment-list-create")
        payload = {
            "appointment": self.appointment.id,
            "provider": Payment.Provider.MTN_MOMO,
            "phone_number": "+237670000000",
            "amount_xaf": 5000,
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], Payment.Status.COMPLETED)
        self.assertIsNotNone(response.data["completed_at"])

    def test_patient_cannot_pay_for_someone_elses_appointment(self):
        self.client.force_authenticate(user=self.other_patient_user)
        url = reverse("payment-list-create")
        payload = {
            "appointment": self.appointment.id,
            "provider": Payment.Provider.ORANGE_MONEY,
            "phone_number": "+237690000000",
            "amount_xaf": 5000,
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_negative_amount_rejected(self):
        self.client.force_authenticate(user=self.patient_user)
        url = reverse("payment-list-create")
        payload = {
            "appointment": self.appointment.id,
            "provider": Payment.Provider.MTN_MOMO,
            "phone_number": "+237670000000",
            "amount_xaf": -100,
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_doctor_cannot_create_payment(self):
        self.client.force_authenticate(user=self.doctor)
        url = reverse("payment-list-create")
        payload = {
            "appointment": self.appointment.id,
            "provider": Payment.Provider.MTN_MOMO,
            "phone_number": "+237670000000",
            "amount_xaf": 5000,
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

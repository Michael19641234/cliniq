from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.patients.models import Patient


class AuthTests(APITestCase):
    def setUp(self):
        self.password = "S3curePass!23"
        self.doctor = User.objects.create_user(
            email="doc@cliniq.test", password=self.password, role=User.Role.DOCTOR, full_name="Dr. House"
        )

    def test_login_returns_access_and_refresh_tokens(self):
        url = reverse("auth-login")
        response = self.client.post(url, {"email": self.doctor.email, "password": self.password}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertEqual(response.data["user"]["role"], User.Role.DOCTOR)

    def test_login_rejects_bad_password(self):
        url = reverse("auth-login")
        response = self.client.post(url, {"email": self.doctor.email, "password": "wrong"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_token_returns_new_access_token(self):
        login_url = reverse("auth-login")
        login_resp = self.client.post(
            login_url, {"email": self.doctor.email, "password": self.password}, format="json"
        )
        refresh_url = reverse("auth-refresh")
        refresh_resp = self.client.post(refresh_url, {"refresh": login_resp.data["refresh"]}, format="json")
        self.assertEqual(refresh_resp.status_code, status.HTTP_200_OK)
        self.assertIn("access", refresh_resp.data)

    def test_password_is_hashed_not_plaintext(self):
        self.assertNotEqual(self.doctor.password, self.password)
        self.assertTrue(self.doctor.password.startswith("pbkdf2_") or len(self.doctor.password) > 20)


class PatientRegistrationTests(APITestCase):
    def test_registration_creates_user_and_linked_patient_and_logs_in(self):
        url = reverse("auth-register")
        payload = {
            "email": "amara@cliniq.test",
            "password": "S3curePass!23",
            "full_name": "Amara Okafor",
            "date_of_birth": "1995-06-01",
            "gender": "FEMALE",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("access", response.data)
        self.assertEqual(response.data["user"]["role"], User.Role.PATIENT)

        user = User.objects.get(email="amara@cliniq.test")
        self.assertEqual(user.role, User.Role.PATIENT)
        patient = Patient.objects.get(user=user)
        self.assertEqual(patient.full_name, "Amara Okafor")
        self.assertEqual(patient.gender, "FEMALE")

    def test_registration_rejects_duplicate_email(self):
        User.objects.create_user(email="amara@cliniq.test", password="pw", role=User.Role.PATIENT)
        url = reverse("auth-register")
        payload = {
            "email": "amara@cliniq.test",
            "password": "S3curePass!23",
            "full_name": "Amara Okafor",
            "date_of_birth": "1995-06-01",
            "gender": "FEMALE",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_rejects_short_password(self):
        url = reverse("auth-register")
        payload = {
            "email": "amara@cliniq.test",
            "password": "short",
            "full_name": "Amara Okafor",
            "date_of_birth": "1995-06-01",
            "gender": "FEMALE",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class StaffManagementTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(email="admin@cliniq.test", password="pw", role=User.Role.ADMIN)
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)

    def test_admin_can_create_doctor_account(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse("staff-list-create")
        payload = {
            "email": "newdoc@cliniq.test",
            "password": "DoctorPass123!",
            "full_name": "Dr. Nkeng",
            "role": "DOCTOR",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="newdoc@cliniq.test")
        self.assertEqual(user.role, User.Role.DOCTOR)
        self.assertTrue(user.check_password("DoctorPass123!"))

    def test_admin_can_create_nurse_account(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse("staff-list-create")
        payload = {"email": "nurse2@cliniq.test", "password": "NursePass123!", "full_name": "Nurse Ada", "role": "NURSE"}
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_non_admin_cannot_create_staff(self):
        self.client.force_authenticate(user=self.doctor)
        url = reverse("staff-list-create")
        payload = {"email": "x@cliniq.test", "password": "SomePass123!", "full_name": "X", "role": "DOCTOR"}
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_cannot_create_admin_or_patient_via_staff_endpoint(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse("staff-list-create")
        payload = {"email": "x@cliniq.test", "password": "SomePass123!", "full_name": "X", "role": "ADMIN"}
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_doctor_list_visible_to_any_authenticated_user(self):
        patient_user = User.objects.create_user(email="p@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.client.force_authenticate(user=patient_user)
        response = self.client.get(reverse("doctor-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        emails = [d["email"] for d in response.data["results"]]
        self.assertIn("doc@cliniq.test", emails)

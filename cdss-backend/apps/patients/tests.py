from datetime import date

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.clinical.models import ClinicalRecord, Diagnosis
from apps.patients.models import Patient


class PatientCRUDTests(APITestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.other_doctor = User.objects.create_user(email="doc2@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.nurse = User.objects.create_user(email="nurse@cliniq.test", password="pw", role=User.Role.NURSE)
        self.admin = User.objects.create_user(email="admin@cliniq.test", password="pw", role=User.Role.ADMIN)
        self.patient = Patient.objects.create(
            full_name="Jane Doe", date_of_birth=date(1980, 1, 1), gender="FEMALE", assigned_doctor=self.doctor
        )

    def test_doctor_can_create_patient(self):
        self.client.force_authenticate(user=self.doctor)
        url = reverse("patient-list")
        payload = {
            "full_name": "John Smith",
            "date_of_birth": "1990-05-05",
            "gender": "MALE",
            "chronic_conditions": ["diabetes"],
            "allergies": [],
            "medications": [],
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_nurse_can_list_but_not_create(self):
        self.client.force_authenticate(user=self.nurse)
        list_url = reverse("patient-list")
        self.assertEqual(self.client.get(list_url).status_code, status.HTTP_200_OK)
        response = self.client.post(
            list_url,
            {"full_name": "X", "date_of_birth": "1990-01-01", "gender": "MALE"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unassigned_doctor_cannot_edit_patient(self):
        self.client.force_authenticate(user=self.other_doctor)
        url = reverse("patient-detail", args=[self.patient.id])
        response = self.client.patch(url, {"full_name": "Changed"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_edit_any_patient(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse("patient-detail", args=[self.patient.id])
        response = self.client.patch(url, {"full_name": "Changed"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_unauthenticated_request_rejected(self):
        url = reverse("patient-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class FamilyProfileTests(APITestCase):
    def setUp(self):
        self.parent_user = User.objects.create_user(email="parent@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.self_record = Patient.objects.create(
            full_name="Parent Person", date_of_birth=date(1990, 1, 1), gender="FEMALE",
            user=self.parent_user, is_primary=True,
        )
        self.other_user = User.objects.create_user(email="other@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.client.force_authenticate(user=self.parent_user)

    def test_can_add_a_dependent(self):
        url = reverse("patient-dependent-create")
        payload = {"full_name": "Little Kid", "date_of_birth": "2020-03-01", "gender": "MALE"}
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        dependent = Patient.objects.get(full_name="Little Kid")
        self.assertEqual(dependent.user_id, self.parent_user.id)
        self.assertFalse(dependent.is_primary)

    def test_mine_lists_self_and_dependents(self):
        Patient.objects.create(
            full_name="Little Kid", date_of_birth=date(2020, 3, 1), gender="MALE",
            user=self.parent_user, is_primary=False,
        )
        response = self.client.get(reverse("patient-mine"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        names = {p["full_name"] for p in response.data["results"]}
        self.assertEqual(names, {"Parent Person", "Little Kid"})

    def test_mine_does_not_leak_other_accounts_patients(self):
        Patient.objects.create(
            full_name="Someone Else's Kid", date_of_birth=date(2019, 1, 1), gender="FEMALE", user=self.other_user
        )
        response = self.client.get(reverse("patient-mine"))
        names = {p["full_name"] for p in response.data["results"]}
        self.assertNotIn("Someone Else's Kid", names)


class FHIRAdapterTests(APITestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient = Patient.objects.create(
            full_name="Jane Doe", date_of_birth=date(1980, 1, 1), gender="FEMALE", assigned_doctor=self.doctor
        )
        self.client.force_authenticate(user=self.doctor)

    def test_fhir_patient_resource(self):
        url = reverse("fhir-patient", args=[self.patient.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["resourceType"], "Patient")
        self.assertEqual(response.json()["gender"], "female")

    def test_fhir_observation_bundle(self):
        record = ClinicalRecord.objects.create(
            patient=self.patient, doctor=self.doctor, lab_values={"potassium": 4.2}
        )
        url = reverse("fhir-patient-observation", args=[self.patient.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        body = response.json()
        self.assertEqual(body["resourceType"], "Bundle")
        self.assertEqual(len(body["entry"]), 1)
        self.assertEqual(body["entry"][0]["resource"]["resourceType"], "Observation")

    def test_fhir_condition_from_top_diagnosis(self):
        record = ClinicalRecord.objects.create(patient=self.patient, doctor=self.doctor)
        Diagnosis.objects.create(
            record=record, rank=1, disease_label="Influenza", icd10_code="J10", probability_score=0.7
        )
        url = reverse("fhir-patient-condition", args=[self.patient.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        body = response.json()
        self.assertEqual(body["resourceType"], "Condition")
        codes = [c["code"] for c in body["code"]["coding"]]
        self.assertIn("J10", codes)

    def test_fhir_condition_404_when_no_diagnosis(self):
        url = reverse("fhir-patient-condition", args=[self.patient.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class MedicalBookletTests(APITestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient_user = User.objects.create_user(email="p@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.other_user = User.objects.create_user(email="other@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.patient = Patient.objects.create(
            full_name="Amara Okafor", date_of_birth=date(1995, 6, 1), gender="FEMALE", user=self.patient_user
        )
        ClinicalRecord.objects.create(patient=self.patient, doctor=self.doctor, symptoms=["fever"])

    def test_patient_can_download_own_booklet(self):
        self.client.force_authenticate(user=self.patient_user)
        url = reverse("patient-booklet", args=[self.patient.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertTrue(response.content.startswith(b"%PDF"))

    def test_patient_cannot_download_someone_elses_booklet(self):
        self.client.force_authenticate(user=self.other_user)
        url = reverse("patient-booklet", args=[self.patient.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_doctor_can_download_any_patients_booklet(self):
        self.client.force_authenticate(user=self.doctor)
        url = reverse("patient-booklet", args=[self.patient.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

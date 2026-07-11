from datetime import date, datetime
from unittest.mock import patch

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.appointments.models import Appointment
from apps.clinical.models import AuditLog, ClinicalRecord, Diagnosis, MedicationReminder, Prescription
from apps.clinical.reminders import generate_reminders
from apps.notifications.models import Notification
from apps.patients.models import Patient

MOCK_DIAGNOSES = [
    {
        "rank": 1,
        "disease_label": "Influenza",
        "icd10_code": "J10",
        "probability": 0.62,
        "shap_top5": [{"feature": "fever", "value": 0.31}],
        "treatment": "Rest, fluids, antivirals if within 48h onset.",
    },
    {
        "rank": 2,
        "disease_label": "Common cold",
        "icd10_code": "J00",
        "probability": 0.21,
        "shap_top5": [{"feature": "cough", "value": 0.12}],
        "treatment": "Supportive care.",
    },
]


class ClinicalRecordCreationTests(APITestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient = Patient.objects.create(
            full_name="Jane Doe", date_of_birth=date(1980, 1, 1), gender="FEMALE", assigned_doctor=self.doctor
        )
        self.client.force_authenticate(user=self.doctor)

    @patch("apps.clinical.views.run_inference", return_value=MOCK_DIAGNOSES)
    def test_creating_record_saves_diagnoses_and_audit_log(self, mock_infer):
        url = reverse("clinical-record-create")
        payload = {
            "patient": self.patient.id,
            "symptoms": ["fever", "cough"],
            "lab_values": {"potassium": 4.0},
            "vital_signs": {"temp_c": 38.9},
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(response.data["diagnoses"]), 2)

        record = ClinicalRecord.objects.get()
        self.assertEqual(Diagnosis.objects.filter(record=record).count(), 2)
        top = Diagnosis.objects.get(record=record, rank=1)
        self.assertEqual(top.disease_label, "Influenza")

        audit_log = AuditLog.objects.get(record=record)
        self.assertEqual(audit_log.top_diagnosis, top)
        self.assertEqual(audit_log.doctor, self.doctor)

    @patch("apps.clinical.views.run_inference", return_value=MOCK_DIAGNOSES)
    def test_critical_lab_triggers_notification(self, mock_infer):
        url = reverse("clinical-record-create")
        payload = {
            "patient": self.patient.id,
            "symptoms": ["fever"],
            "lab_values": {"potassium": 7.5},
            "vital_signs": {},
        }
        with self.settings(CRITICAL_LAB_THRESHOLDS={"potassium": {"low": 2.5, "high": 6.5}}):
            response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Notification.objects.filter(recipient=self.doctor, severity="CRITICAL").exists())

    def test_nurse_cannot_create_record(self):
        nurse = User.objects.create_user(email="nurse@cliniq.test", password="pw", role=User.Role.NURSE)
        self.client.force_authenticate(user=nurse)
        url = reverse("clinical-record-create")
        response = self.client.post(
            url, {"patient": self.patient.id, "symptoms": [], "lab_values": {}, "vital_signs": {}}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


MOCK_CHOLERA_DIAGNOSES = [
    {
        "rank": 1,
        "disease_label": "Cholera",
        "icd10_code": "A00",
        "probability": 0.85,
        "shap_top5": [{"feature": "watery_diarrhea", "value": 1.2}],
        "treatment": "Immediate oral rehydration salts (ORS); IV fluids for severe dehydration.",
    },
]

MOCK_ROUTINE_DIAGNOSES = [
    {
        "rank": 1,
        "disease_label": "Common cold",
        "icd10_code": "J00",
        "probability": 0.3,
        "shap_top5": [{"feature": "sneezing", "value": 0.2}],
        "treatment": "Supportive care.",
    },
]


class PatientSelfCheckTests(APITestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient_user = User.objects.create_user(
            email="patient@cliniq.test", password="pw", role=User.Role.PATIENT
        )
        self.patient = Patient.objects.create(
            full_name="Amara Okafor", date_of_birth=date(1995, 6, 1), gender="FEMALE", user=self.patient_user
        )
        self.other_patient = Patient.objects.create(
            full_name="Someone Else", date_of_birth=date(1990, 1, 1), gender="MALE"
        )
        self.client.force_authenticate(user=self.patient_user)

    @patch("apps.clinical.views.run_inference", return_value=MOCK_CHOLERA_DIAGNOSES)
    def test_patient_cannot_self_check_for_a_patient_they_dont_manage(self, mock_infer):
        url = reverse("clinical-record-create")
        payload = {
            "patient": self.other_patient.id,  # not a family member they manage
            "symptoms": ["watery_diarrhea", "vomiting"],
            "lab_values": {},
            "vital_signs": {},
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(ClinicalRecord.objects.exists())

    @patch("apps.clinical.views.run_inference", return_value=MOCK_CHOLERA_DIAGNOSES)
    def test_self_check_strips_lab_values(self, mock_infer):
        url = reverse("clinical-record-create")
        payload = {
            "patient": self.patient.id,
            "symptoms": ["watery_diarrhea", "vomiting"],
            "lab_values": {"potassium": 7.5},  # patients can't have lab values; should be stripped
            "vital_signs": {"temp_c": 37.0},
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        record = ClinicalRecord.objects.get()
        self.assertEqual(record.patient_id, self.patient.id)
        self.assertEqual(record.lab_values, {})
        self.assertEqual(record.source, ClinicalRecord.Source.SELF_REPORTED)
        self.assertIsNone(record.doctor)
        self.assertFalse(AuditLog.objects.filter(record=record).exists())

    @patch("apps.clinical.views.run_inference", return_value=MOCK_CHOLERA_DIAGNOSES)
    def test_dangerous_disease_triggers_immediate_urgency(self, mock_infer):
        url = reverse("clinical-record-create")
        payload = {"patient": self.patient.id, "symptoms": ["watery_diarrhea", "vomiting"], "lab_values": {}, "vital_signs": {}}
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.data["urgency_level"], ClinicalRecord.Urgency.IMMEDIATE)
        self.assertIsNotNone(response.data["urgency_message"])

    @patch("apps.clinical.views.run_inference", return_value=MOCK_ROUTINE_DIAGNOSES)
    def test_red_flag_symptom_combo_overrides_low_probability(self, mock_infer):
        url = reverse("clinical-record-create")
        payload = {
            "patient": self.patient.id,
            "symptoms": ["fever", "neck_stiffness"],
            "lab_values": {},
            "vital_signs": {},
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.data["urgency_level"], ClinicalRecord.Urgency.IMMEDIATE)

    @patch("apps.clinical.views.run_inference", return_value=MOCK_ROUTINE_DIAGNOSES)
    def test_routine_case_gets_routine_urgency(self, mock_infer):
        url = reverse("clinical-record-create")
        payload = {"patient": self.patient.id, "symptoms": ["sneezing", "runny_nose"], "lab_values": {}, "vital_signs": {}}
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.data["urgency_level"], ClinicalRecord.Urgency.ROUTINE)

    def test_patient_without_linked_profile_is_rejected(self):
        orphan_user = User.objects.create_user(email="orphan@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.client.force_authenticate(user=orphan_user)
        url = reverse("clinical-record-create")
        response = self.client.post(
            url, {"patient": self.patient.id, "symptoms": [], "lab_values": {}, "vital_signs": {}}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class PatientHistoryTests(APITestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient_user = User.objects.create_user(
            email="patient@cliniq.test", password="pw", role=User.Role.PATIENT
        )
        self.patient = Patient.objects.create(
            full_name="Amara Okafor", date_of_birth=date(1995, 6, 1), gender="FEMALE", user=self.patient_user
        )
        self.other_patient = Patient.objects.create(
            full_name="Someone Else", date_of_birth=date(1990, 1, 1), gender="MALE"
        )
        ClinicalRecord.objects.create(
            patient=self.patient, doctor=None, source=ClinicalRecord.Source.SELF_REPORTED, symptoms=["fever"]
        )

    def test_doctor_can_view_patient_history(self):
        self.client.force_authenticate(user=self.doctor)
        url = reverse("patient-record-history", args=[self.patient.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["source"], ClinicalRecord.Source.SELF_REPORTED)

    def test_patient_can_view_own_history(self):
        self.client.force_authenticate(user=self.patient_user)
        url = reverse("patient-record-history", args=[self.patient.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_patient_cannot_view_someone_elses_history(self):
        self.client.force_authenticate(user=self.patient_user)
        url = reverse("patient-record-history", args=[self.other_patient.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class PrescriptionTests(APITestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.other_doctor = User.objects.create_user(email="doc2@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient_user = User.objects.create_user(email="p@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.patient = Patient.objects.create(
            full_name="Amara Okafor", date_of_birth=date(1995, 6, 1), gender="FEMALE", user=self.patient_user
        )
        self.record = ClinicalRecord.objects.create(patient=self.patient, doctor=self.doctor)
        self.medications = [{"name": "Doxycycline", "dosage": "100mg", "frequency": "2x daily", "duration": "7 days"}]

    def test_doctor_can_issue_prescription_for_own_consultation(self):
        self.client.force_authenticate(user=self.doctor)
        url = reverse("prescription-create", args=[self.record.id])
        response = self.client.post(url, {"medications": self.medications, "notes": "Take with food"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        prescription = Prescription.objects.get()
        self.assertEqual(prescription.patient_id, self.patient.id)
        self.assertEqual(prescription.doctor_id, self.doctor.id)

    def test_doctor_cannot_issue_prescription_for_someone_elses_consultation(self):
        self.client.force_authenticate(user=self.other_doctor)
        url = reverse("prescription-create", args=[self.record.id])
        response = self.client.post(url, {"medications": self.medications}, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_empty_medications_rejected(self):
        self.client.force_authenticate(user=self.doctor)
        url = reverse("prescription-create", args=[self.record.id])
        response = self.client.post(url, {"medications": []}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patient_sees_own_prescriptions_only(self):
        Prescription.objects.create(
            record=self.record, doctor=self.doctor, patient=self.patient, medications=self.medications
        )
        other_patient = Patient.objects.create(full_name="Someone Else", date_of_birth=date(1990, 1, 1), gender="MALE")
        other_record = ClinicalRecord.objects.create(patient=other_patient, doctor=self.doctor)
        Prescription.objects.create(
            record=other_record, doctor=self.doctor, patient=other_patient, medications=self.medications
        )

        self.client.force_authenticate(user=self.patient_user)
        response = self.client.get(reverse("prescription-list"))
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["patient"], self.patient.id)

    def test_issuing_with_reminders_enabled_generates_reminder_rows(self):
        self.client.force_authenticate(user=self.doctor)
        url = reverse("prescription-create", args=[self.record.id])
        payload = {
            "medications": self.medications,
            "reminders_enabled": True,
            "reminder_times_per_day": 2,
            "reminder_duration_days": 3,
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        prescription = Prescription.objects.get()
        self.assertEqual(MedicationReminder.objects.filter(prescription=prescription).count(), 6)
        self.assertIsNotNone(response.data["next_reminder"])

    def test_issuing_without_reminders_enabled_generates_none(self):
        self.client.force_authenticate(user=self.doctor)
        url = reverse("prescription-create", args=[self.record.id])
        response = self.client.post(url, {"medications": self.medications}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(MedicationReminder.objects.count(), 0)
        self.assertIsNone(response.data["next_reminder"])

    def test_enabling_reminders_without_schedule_fields_is_rejected(self):
        self.client.force_authenticate(user=self.doctor)
        url = reverse("prescription-create", args=[self.record.id])
        response = self.client.post(
            url, {"medications": self.medications, "reminders_enabled": True}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class MedicationReminderGenerationTests(APITestCase):
    """Pure-function tests for the slot-spacing math -- no DB writes needed
    since generate_reminders() returns unsaved instances."""

    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient = Patient.objects.create(full_name="Jane Doe", date_of_birth=date(1980, 1, 1), gender="FEMALE")
        self.record = ClinicalRecord.objects.create(patient=self.patient, doctor=self.doctor)

    def _prescription(self, times_per_day=None, duration_days=None):
        return Prescription.objects.create(
            record=self.record,
            doctor=self.doctor,
            patient=self.patient,
            medications=[{"name": "Amoxicillin"}, {"name": "Paracetamol"}],
            reminders_enabled=bool(times_per_day and duration_days),
            reminder_times_per_day=times_per_day,
            reminder_duration_days=duration_days,
        )

    def test_returns_empty_list_when_schedule_fields_unset(self):
        prescription = self._prescription()
        self.assertEqual(generate_reminders(prescription), [])

    def test_generates_times_per_day_times_duration_rows(self):
        prescription = self._prescription(times_per_day=3, duration_days=5)
        reminders = generate_reminders(prescription)
        self.assertEqual(len(reminders), 15)

    def test_medication_summary_combines_all_medication_names(self):
        prescription = self._prescription(times_per_day=1, duration_days=1)
        reminders = generate_reminders(prescription)
        self.assertEqual(reminders[0].medication_summary, "Amoxicillin, Paracetamol")

    def test_slots_fall_within_waking_hours_window(self):
        prescription = self._prescription(times_per_day=4, duration_days=1)
        reminders = generate_reminders(prescription)
        for reminder in reminders:
            local_time = timezone.localtime(reminder.scheduled_for).time()
            self.assertGreaterEqual(local_time.hour, 8)
            self.assertLessEqual(local_time.hour, 20)

    def test_single_daily_reminder_lands_at_midday(self):
        prescription = self._prescription(times_per_day=1, duration_days=1)
        reminders = generate_reminders(prescription)
        self.assertEqual(len(reminders), 1)
        self.assertEqual(timezone.localtime(reminders[0].scheduled_for).hour, 14)


class ClinicalAnalyticsTests(APITestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.other_doctor = User.objects.create_user(email="doc2@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.admin = User.objects.create_user(email="admin@cliniq.test", password="pw", role=User.Role.ADMIN)
        self.patient = Patient.objects.create(full_name="Jane Doe", date_of_birth=date(1980, 1, 1), gender="FEMALE")

        record1 = ClinicalRecord.objects.create(
            patient=self.patient, doctor=self.doctor, urgency_level=ClinicalRecord.Urgency.IMMEDIATE
        )
        Diagnosis.objects.create(record=record1, rank=1, disease_label="Malaria", icd10_code="B54", probability_score=0.7)
        record2 = ClinicalRecord.objects.create(
            patient=self.patient, doctor=self.doctor, urgency_level=ClinicalRecord.Urgency.ROUTINE
        )
        Diagnosis.objects.create(record=record2, rank=1, disease_label="Malaria", icd10_code="B54", probability_score=0.5)
        # A record under a different doctor -- must not leak into the first doctor's view.
        other_record = ClinicalRecord.objects.create(patient=self.patient, doctor=self.other_doctor)
        Diagnosis.objects.create(
            record=other_record, rank=1, disease_label="Typhoid fever", icd10_code="A01", probability_score=0.6
        )

        Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            requested_datetime=timezone.make_aware(datetime(2026, 8, 1, 10, 0)),
            status=Appointment.Status.ACCEPTED,
        )

    def test_doctor_sees_only_their_own_aggregates(self):
        self.client.force_authenticate(user=self.doctor)
        response = self.client.get(reverse("clinical-analytics"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total_records"], 2)
        self.assertEqual(response.data["urgency_breakdown"].get("IMMEDIATE"), 1)
        self.assertEqual(response.data["urgency_breakdown"].get("ROUTINE"), 1)
        trend_labels = {row["disease_label"] for row in response.data["diagnosis_trends"]}
        self.assertEqual(trend_labels, {"Malaria"})
        self.assertEqual(response.data["appointment_status_breakdown"].get("ACCEPTED"), 1)

    def test_admin_sees_system_wide_aggregates(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.get(reverse("clinical-analytics"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total_records"], 3)
        trend_labels = {row["disease_label"] for row in response.data["diagnosis_trends"]}
        self.assertEqual(trend_labels, {"Malaria", "Typhoid fever"})

    def test_patient_cannot_access_analytics(self):
        patient_user = User.objects.create_user(email="p@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.client.force_authenticate(user=patient_user)
        response = self.client.get(reverse("clinical-analytics"))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class AuditLogUpdateTests(APITestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient = Patient.objects.create(full_name="Jane Doe", date_of_birth=date(1980, 1, 1), gender="FEMALE")
        self.record = ClinicalRecord.objects.create(patient=self.patient, doctor=self.doctor)
        self.audit_log = AuditLog.objects.create(record=self.record, doctor=self.doctor)
        self.client.force_authenticate(user=self.doctor)

    def test_doctor_can_record_acceptance_decision(self):
        url = reverse("audit-detail", args=[self.audit_log.id])
        response = self.client.patch(
            url, {"suggestion_accepted": True, "physician_notes": "Agreed with top diagnosis."}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.audit_log.refresh_from_db()
        self.assertTrue(self.audit_log.suggestion_accepted)
        self.assertEqual(self.audit_log.physician_notes, "Agreed with top diagnosis.")

    def test_only_admin_can_list_audit_logs(self):
        admin = User.objects.create_user(email="admin@cliniq.test", password="pw", role=User.Role.ADMIN)

        self.client.force_authenticate(user=self.doctor)
        self.assertEqual(self.client.get(reverse("audit-list")).status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=admin)
        response = self.client.get(reverse("audit-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["results"][0]["patient_name"], "Jane Doe")

    @patch("apps.clinical.views.notify")
    def test_finalizing_decision_pushes_patient_with_portal_account(self, mock_notify):
        patient_user = User.objects.create_user(email="jane@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.patient.user = patient_user
        self.patient.save()

        url = reverse("audit-detail", args=[self.audit_log.id])
        response = self.client.patch(
            url,
            {
                "suggestion_accepted": True,
                "physician_notes": "Agreed.",
                "decision_timestamp": timezone.now().isoformat(),
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_notify.assert_called_once()
        call_args = mock_notify.call_args
        self.assertEqual(call_args.args[0], patient_user)
        self.assertEqual(call_args.kwargs["url"], f"/self-check/{self.record.id}")

    @patch("apps.clinical.views.notify")
    def test_no_push_when_patient_has_no_portal_account(self, mock_notify):
        url = reverse("audit-detail", args=[self.audit_log.id])
        response = self.client.patch(
            url,
            {"suggestion_accepted": True, "decision_timestamp": timezone.now().isoformat()},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_notify.assert_not_called()

    @patch("apps.clinical.views.notify")
    def test_re_patching_an_already_decided_record_does_not_resend_push(self, mock_notify):
        patient_user = User.objects.create_user(email="jane@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.patient.user = patient_user
        self.patient.save()
        self.audit_log.decision_timestamp = timezone.now()
        self.audit_log.save()

        url = reverse("audit-detail", args=[self.audit_log.id])
        response = self.client.patch(url, {"physician_notes": "Updated note."}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_notify.assert_not_called()

    def test_finalizing_decision_creates_in_app_notification(self):
        patient_user = User.objects.create_user(email="jane@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.patient.user = patient_user
        self.patient.save()

        url = reverse("audit-detail", args=[self.audit_log.id])
        self.client.patch(url, {"suggestion_accepted": True, "decision_timestamp": timezone.now().isoformat()}, format="json")

        notification = Notification.objects.get(recipient=patient_user)
        self.assertIn("Diagnosis ready", notification.message)
        self.assertEqual(notification.url, f"/self-check/{self.record.id}")

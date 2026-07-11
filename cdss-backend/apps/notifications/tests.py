from datetime import date, timedelta
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.utils import timezone

from apps.accounts.models import User
from apps.clinical.models import ClinicalRecord, MedicationReminder, Prescription
from apps.notifications.models import Notification
from apps.notifications.scheduler import check_and_send_reminders
from apps.notifications.services import check_critical_labs
from apps.patients.models import Patient

THRESHOLDS = {"potassium": {"low": 2.5, "high": 6.5}, "glucose": {"low": 40, "high": 400}}


@override_settings(CRITICAL_LAB_THRESHOLDS=THRESHOLDS)
class CriticalLabNotificationTests(TestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient = Patient.objects.create(
            full_name="Jane Doe",
            date_of_birth=date(1980, 1, 1),
            gender="FEMALE",
            assigned_doctor=self.doctor,
        )

    def test_creates_critical_notification_on_breach(self):
        record = ClinicalRecord.objects.create(
            patient=self.patient, doctor=self.doctor, symptoms=["fever"], lab_values={"potassium": 7.2}
        )
        created = check_critical_labs(record)
        self.assertEqual(len(created), 1)
        self.assertEqual(created[0].severity, Notification.Severity.CRITICAL)
        self.assertEqual(created[0].recipient, self.doctor)

    def test_no_notification_when_within_range(self):
        record = ClinicalRecord.objects.create(
            patient=self.patient, doctor=self.doctor, symptoms=["fever"], lab_values={"potassium": 4.0}
        )
        created = check_critical_labs(record)
        self.assertEqual(len(created), 0)

    def test_ignores_unconfigured_lab_names(self):
        record = ClinicalRecord.objects.create(
            patient=self.patient, doctor=self.doctor, symptoms=[], lab_values={"unknown_test": 9999}
        )
        created = check_critical_labs(record)
        self.assertEqual(len(created), 0)


class MedicationReminderSchedulerTests(TestCase):
    def setUp(self):
        self.doctor = User.objects.create_user(email="doc@cliniq.test", password="pw", role=User.Role.DOCTOR)
        self.patient_user = User.objects.create_user(email="p@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.patient = Patient.objects.create(
            full_name="Amara Okafor", date_of_birth=date(1995, 6, 1), gender="FEMALE", user=self.patient_user
        )
        record = ClinicalRecord.objects.create(patient=self.patient, doctor=self.doctor)
        self.prescription = Prescription.objects.create(
            record=record,
            doctor=self.doctor,
            patient=self.patient,
            medications=[{"name": "Doxycycline"}],
            reminders_enabled=True,
            reminder_times_per_day=1,
            reminder_duration_days=1,
        )

    @patch("apps.notifications.scheduler.notify")
    def test_sends_and_marks_due_reminders(self, mock_notify):
        due = MedicationReminder.objects.create(
            prescription=self.prescription,
            patient=self.patient,
            medication_summary="Doxycycline",
            scheduled_for=timezone.now() - timedelta(minutes=5),
        )
        sent_count = check_and_send_reminders()
        self.assertEqual(sent_count, 1)
        due.refresh_from_db()
        self.assertTrue(due.sent)
        self.assertIsNotNone(due.sent_at)
        mock_notify.assert_called_once()
        self.assertEqual(mock_notify.call_args.args[0], self.patient_user)

    @patch("apps.notifications.scheduler.notify")
    def test_leaves_not_yet_due_reminders_untouched(self, mock_notify):
        future = MedicationReminder.objects.create(
            prescription=self.prescription,
            patient=self.patient,
            medication_summary="Doxycycline",
            scheduled_for=timezone.now() + timedelta(hours=2),
        )
        sent_count = check_and_send_reminders()
        self.assertEqual(sent_count, 0)
        future.refresh_from_db()
        self.assertFalse(future.sent)
        mock_notify.assert_not_called()

    @patch("apps.notifications.scheduler.notify")
    def test_already_sent_reminders_are_not_resent(self, mock_notify):
        MedicationReminder.objects.create(
            prescription=self.prescription,
            patient=self.patient,
            medication_summary="Doxycycline",
            scheduled_for=timezone.now() - timedelta(minutes=5),
            sent=True,
            sent_at=timezone.now(),
        )
        sent_count = check_and_send_reminders()
        self.assertEqual(sent_count, 0)
        mock_notify.assert_not_called()

    def test_sending_reminder_creates_in_app_notification(self):
        MedicationReminder.objects.create(
            prescription=self.prescription,
            patient=self.patient,
            medication_summary="Doxycycline",
            scheduled_for=timezone.now() - timedelta(minutes=5),
        )
        check_and_send_reminders()
        notification = Notification.objects.get(recipient=self.patient_user)
        self.assertIn("Medication reminder", notification.message)
        self.assertEqual(notification.url, "/prescriptions")

"""Generates concrete MedicationReminder rows for a prescription with
reminders enabled, spacing reminder_times_per_day slots across a fixed
waking-hours window for reminder_duration_days days starting the day the
prescription is issued. Kept pure (returns unsaved instances, no DB access)
so the scheduling math is directly testable."""
from datetime import datetime, timedelta

from django.utils import timezone

from apps.clinical.models import MedicationReminder

WINDOW_START_HOUR = 8
WINDOW_END_HOUR = 20


def generate_reminders(prescription):
    times_per_day = prescription.reminder_times_per_day
    duration_days = prescription.reminder_duration_days
    if not times_per_day or not duration_days:
        return []

    medication_summary = ", ".join(m["name"] for m in prescription.medications if m.get("name"))
    issued_at = prescription.issued_at or timezone.now()
    start_date = timezone.localtime(issued_at).date()

    window_minutes = (WINDOW_END_HOUR - WINDOW_START_HOUR) * 60
    if times_per_day == 1:
        offsets = [window_minutes // 2]
    else:
        step = window_minutes // (times_per_day - 1)
        offsets = [i * step for i in range(times_per_day)]

    tz = timezone.get_current_timezone()
    reminders = []
    for day in range(duration_days):
        day_date = start_date + timedelta(days=day)
        for offset in offsets:
            hour, minute = divmod(WINDOW_START_HOUR * 60 + offset, 60)
            naive = datetime.combine(day_date, datetime.min.time()).replace(hour=hour, minute=minute)
            reminders.append(
                MedicationReminder(
                    prescription=prescription,
                    patient=prescription.patient,
                    medication_summary=medication_summary,
                    scheduled_for=timezone.make_aware(naive, tz),
                )
            )
    return reminders

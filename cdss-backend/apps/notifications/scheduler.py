"""Periodic job (wired in apps/notifications/apps.py) that sends due
medication reminders via the existing Web Push channel. A plain, directly
callable function rather than a Celery task -- the project has no
task-queue infrastructure, so APScheduler ticks this on an interval from
inside the Django process itself."""
import logging

from django.utils import timezone

from apps.clinical.models import MedicationReminder
from apps.notifications.push import notify

logger = logging.getLogger(__name__)


def check_and_send_reminders():
    due = MedicationReminder.objects.filter(sent=False, scheduled_for__lte=timezone.now()).select_related(
        "patient__user"
    )
    sent_count = 0
    for reminder in due:
        if not reminder.patient.user:
            continue
        notify(
            reminder.patient.user,
            title="Medication reminder",
            body=f"Time to take: {reminder.medication_summary}",
            url="/prescriptions",
        )
        reminder.sent = True
        reminder.sent_at = timezone.now()
        reminder.save(update_fields=["sent", "sent_at"])
        sent_count += 1
    if sent_count:
        logger.info("Sent %d medication reminder(s).", sent_count)
    return sent_count

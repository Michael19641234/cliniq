from django.conf import settings

from apps.notifications.models import Notification


def check_critical_labs(record):
    """Inspect a ClinicalRecord's lab_values against configured critical
    thresholds and create a CRITICAL Notification for the treating doctor
    for each breach found. Returns the list of Notifications created."""
    thresholds = settings.CRITICAL_LAB_THRESHOLDS
    recipient = record.doctor or record.patient.assigned_doctor
    if recipient is None:
        return []

    created = []
    for lab_name, value in record.lab_values.items():
        bounds = thresholds.get(lab_name)
        if not bounds or value is None:
            continue
        try:
            value = float(value)
        except (TypeError, ValueError):
            continue

        low = bounds.get("low")
        high = bounds.get("high")
        breached = (low is not None and value < low) or (high is not None and value > high)
        if breached:
            notification = Notification.objects.create(
                recipient=recipient,
                message=(
                    f"Critical lab value for {record.patient.full_name}: "
                    f"{lab_name} = {value} (record #{record.id})"
                ),
                severity=Notification.Severity.CRITICAL,
            )
            created.append(notification)
    return created

"""
Computes open appointment slots for a doctor on a given date, from their
recurring DoctorAvailability windows minus already-booked slots. Pure
function (no request/view coupling) so it's easy to unit test directly.
"""
from datetime import datetime, timedelta

from django.utils import timezone


def compute_open_slots(for_date, availability_qs, booked_datetimes):
    """
    availability_qs: a doctor's DoctorAvailability rows (any weekday -- the
        matching weekday is filtered here, not by the caller).
    booked_datetimes: iterable of timezone-aware datetimes already taken by
        active (PENDING/ACCEPTED) appointments for this doctor.
    Returns a sorted list of timezone-aware datetimes representing open
    slot start times.
    """
    booked = set(booked_datetimes)
    windows = [w for w in availability_qs if w.weekday == for_date.weekday()]

    open_slots = []
    for window in windows:
        slot_start = datetime.combine(for_date, window.start_time)
        window_end = datetime.combine(for_date, window.end_time)
        step = timedelta(minutes=window.slot_minutes)

        slot_start = timezone.make_aware(slot_start) if timezone.is_naive(slot_start) else slot_start
        window_end = timezone.make_aware(window_end) if timezone.is_naive(window_end) else window_end

        current = slot_start
        while current + step <= window_end:
            if current not in booked and current > timezone.now():
                open_slots.append(current)
            current += step

    return sorted(open_slots)

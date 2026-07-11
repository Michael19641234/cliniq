"""
Deterministic simulated "pharmacie de garde" (on-duty pharmacy) rotation.

Real on-duty schedules in Douala are published weekly by the Ordre National
des Pharmaciens and aren't available to us as a live feed -- this picks one
pharmacy per neighborhood per day using a stable, reproducible formula, so
the demo shows a plausible rotation rather than random noise on every
request. This is NOT a live schedule; the UI must make clear that callers
should confirm by phone before relying on it.
"""
from datetime import date


def _neighborhood_seed(neighborhood: str) -> int:
    return sum(ord(c) for c in neighborhood)


def compute_on_duty_ids(pharmacies, for_date=None):
    """`pharmacies` is an iterable of Pharmacy instances. Returns a set of
    pharmacy IDs that are "on duty" for `for_date` (defaults to today):
    one deterministically-rotated pharmacy per neighborhood, plus any
    pharmacy that is always open (`is_24h`)."""
    for_date = for_date or date.today()
    day_of_year = for_date.timetuple().tm_yday

    by_neighborhood = {}
    for pharmacy in pharmacies:
        by_neighborhood.setdefault(pharmacy.neighborhood, []).append(pharmacy)

    on_duty_ids = set()
    for neighborhood, group in by_neighborhood.items():
        group = sorted(group, key=lambda p: p.id)
        index = (day_of_year + _neighborhood_seed(neighborhood)) % len(group)
        on_duty_ids.add(group[index].id)

    for pharmacy in pharmacies:
        if pharmacy.is_24h:
            on_duty_ids.add(pharmacy.id)

    return on_duty_ids

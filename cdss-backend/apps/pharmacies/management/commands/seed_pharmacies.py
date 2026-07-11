"""
Seeds real, named pharmacies across Douala, Cameroon (researched via web
search -- see the plan/PR notes for sources). Coordinates are approximate
(neighborhood-level), not precise geocoding -- good enough for a "nearest
pharmacy" demo, not for real navigation-grade accuracy.
"""
from django.core.management.base import BaseCommand

from apps.pharmacies.models import Pharmacy

PHARMACIES = [
    {
        "name": "Pharmacie Akwa-Nord",
        "neighborhood": "Akwa-Nord",
        "address": "Bonabassem, Akwa-Nord, Douala",
        "phone": "",
        "latitude": 4.0555,
        "longitude": 9.6985,
        "is_24h": True,
    },
    {
        "name": "Pharmacie des Hôpitaux",
        "neighborhood": "Akwa",
        "address": "Face Direction Générale Bocom, Akwa, Douala",
        "phone": "+237 233 49 29 46",
        "latitude": 4.0469,
        "longitude": 9.6975,
        "is_24h": False,
    },
    {
        "name": "Pharmacie de la République",
        "neighborhood": "Akwa",
        "address": "Akwa, Douala",
        "phone": "",
        "latitude": 4.0478,
        "longitude": 9.6990,
        "is_24h": False,
    },
    {
        "name": "Pharmacie Saint Nicolas",
        "neighborhood": "Bonanjo",
        "address": "Av. du Général de Gaulle, face CRTV, Bonanjo, Douala",
        "phone": "",
        "latitude": 4.0432,
        "longitude": 9.6928,
        "is_24h": False,
    },
    {
        "name": "Pharmacie De Gaulle",
        "neighborhood": "Bonanjo",
        "address": "Av. du Général de Gaulle, Bonanjo, Douala",
        "phone": "",
        "latitude": 4.0440,
        "longitude": 9.6935,
        "is_24h": False,
    },
    {
        "name": "Pharmacie Bonanjo",
        "neighborhood": "Bonanjo",
        "address": "Bonanjo, Douala",
        "phone": "",
        "latitude": 4.0425,
        "longitude": 9.6942,
        "is_24h": False,
    },
    {
        "name": "Pharmacie du Plateau",
        "neighborhood": "Bonapriso",
        "address": "858 Av. Paul Soppo Priso, Bonapriso, Douala",
        "phone": "+237 679 70 46 26",
        "latitude": 4.0333,
        "longitude": 9.7048,
        "is_24h": False,
    },
    {
        "name": "Pharmacie de l'Horizon",
        "neighborhood": "Bepanda",
        "address": "Près Carrefour Boulangerie de la Paix, Bepanda, Douala",
        "phone": "",
        "latitude": 4.0705,
        "longitude": 9.7255,
        "is_24h": False,
    },
    {
        "name": "Pharmacie Les Oliviers",
        "neighborhood": "Bepanda",
        "address": "Bépanda Tonnerre, Douala",
        "phone": "+237 233 40 32 22",
        "latitude": 4.0722,
        "longitude": 9.7268,
        "is_24h": False,
    },
    {
        "name": "Pharmacie La Patience",
        "neighborhood": "Makepe",
        "address": "Carrefour Snec, Makepe, Douala",
        "phone": "",
        "latitude": 4.0852,
        "longitude": 9.7452,
        "is_24h": False,
    },
    {
        "name": "Pharmacie de la Côte",
        "neighborhood": "Bali",
        "address": "Essao Bali, Douala",
        "phone": "233 42 64 57",
        "latitude": 4.0498,
        "longitude": 9.6848,
        "is_24h": False,
    },
    {
        "name": "Pharmacie Mondial",
        "neighborhood": "Deido",
        "address": "Grand Moulin, Deido, Douala",
        "phone": "233 06 00 48",
        "latitude": 4.0682,
        "longitude": 9.6952,
        "is_24h": False,
    },
    {
        "name": "Pharmacie Coupole",
        "neighborhood": "Deido",
        "address": "Ecole Publique Deido, Douala",
        "phone": "233 40 25 36",
        "latitude": 4.0695,
        "longitude": 9.6968,
        "is_24h": False,
    },
    # -- Bonaberi (Douala IV, west bank of the Wouri) --
    {
        "name": "Pharmacie Yapaki",
        "neighborhood": "Bonaberi",
        "address": "Bonaberi Ndobo, Douala",
        "phone": "",
        "latitude": 4.0680,
        "longitude": 9.6580,
        "is_24h": False,
    },
    {
        "name": "Africa Pharmacy",
        "neighborhood": "Bonaberi",
        "address": "Face boulangerie du rail, Bonaberi, Douala",
        "phone": "",
        "latitude": 4.0720,
        "longitude": 9.6620,
        "is_24h": False,
    },
    {
        "name": "Pharmacie De Bonaberi",
        "neighborhood": "Bonaberi",
        "address": "Bonaberi, Douala",
        "phone": "233 39 46 42",
        "latitude": 4.0700,
        "longitude": 9.6600,
        "is_24h": False,
    },
]


class Command(BaseCommand):
    help = "Seeds real, named pharmacies across Douala neighborhoods."

    def handle(self, *args, **options):
        created, updated = 0, 0
        for entry in PHARMACIES:
            _, was_created = Pharmacy.objects.update_or_create(name=entry["name"], defaults=entry)
            created += was_created
            updated += not was_created
        self.stdout.write(self.style.SUCCESS(f"Seeded pharmacies: {created} created, {updated} updated."))

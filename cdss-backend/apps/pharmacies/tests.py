from datetime import date

from django.urls import reverse
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.pharmacies.duty import compute_on_duty_ids
from apps.pharmacies.models import Pharmacy


class DutyRotationTests(APITestCase):
    def setUp(self):
        self.always_open = Pharmacy.objects.create(
            name="Pharmacie Akwa-Nord", neighborhood="Akwa-Nord", latitude=4.0555, longitude=9.6985, is_24h=True
        )
        self.a1 = Pharmacy.objects.create(name="Pharmacie A1", neighborhood="Akwa", latitude=4.04, longitude=9.69)
        self.a2 = Pharmacy.objects.create(name="Pharmacie A2", neighborhood="Akwa", latitude=4.041, longitude=9.691)
        self.a3 = Pharmacy.objects.create(name="Pharmacie A3", neighborhood="Akwa", latitude=4.042, longitude=9.692)

    def test_always_open_pharmacy_is_always_on_duty(self):
        on_duty = compute_on_duty_ids(Pharmacy.objects.all(), for_date=date(2026, 7, 7))
        self.assertIn(self.always_open.id, on_duty)

    def test_exactly_one_akwa_pharmacy_on_duty_per_day(self):
        on_duty = compute_on_duty_ids(Pharmacy.objects.all(), for_date=date(2026, 7, 7))
        akwa_ids = {self.a1.id, self.a2.id, self.a3.id}
        self.assertEqual(len(on_duty & akwa_ids), 1)

    def test_rotation_is_deterministic_for_same_date(self):
        first = compute_on_duty_ids(Pharmacy.objects.all(), for_date=date(2026, 7, 7))
        second = compute_on_duty_ids(Pharmacy.objects.all(), for_date=date(2026, 7, 7))
        self.assertEqual(first, second)

    def test_rotation_changes_across_different_dates(self):
        results = {
            tuple(sorted(compute_on_duty_ids(Pharmacy.objects.all(), for_date=date(2026, 7, day))))
            for day in range(1, 8)
        }
        # Over a week, the Akwa on-duty pharmacy should rotate (not be identical every day).
        self.assertGreater(len(results), 1)


class PharmacyNearbyEndpointTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="p@cliniq.test", password="pw", role=User.Role.PATIENT)
        self.client.force_authenticate(user=self.user)
        # Douala Akwa area (~4.047, 9.698) and a far-away point (Yaounde-ish).
        self.near = Pharmacy.objects.create(name="Near Pharmacy", neighborhood="Akwa", latitude=4.047, longitude=9.698)
        self.far = Pharmacy.objects.create(name="Far Pharmacy", neighborhood="Yaounde", latitude=3.848, longitude=11.502)

    def test_results_sorted_by_distance(self):
        url = reverse("pharmacy-nearby") + "?lat=4.048&lng=9.700"
        response = self.client.get(url)
        names = [p["name"] for p in response.data["results"]]
        self.assertEqual(names[0], "Near Pharmacy")
        self.assertLess(response.data["results"][0]["distance_km"], response.data["results"][1]["distance_km"])

    def test_neighborhood_filter(self):
        url = reverse("pharmacy-nearby") + "?neighborhood=Akwa"
        response = self.client.get(url)
        names = [p["name"] for p in response.data["results"]]
        self.assertEqual(names, ["Near Pharmacy"])

    def test_on_duty_today_is_present_in_response(self):
        url = reverse("pharmacy-nearby")
        response = self.client.get(url)
        for pharmacy in response.data["results"]:
            self.assertIn("on_duty_today", pharmacy)

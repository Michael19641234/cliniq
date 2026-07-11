from rest_framework.generics import ListAPIView
from rest_framework.exceptions import ValidationError

from apps.pharmacies.distance import haversine_km
from apps.pharmacies.duty import compute_on_duty_ids
from apps.pharmacies.models import Pharmacy
from apps.pharmacies.serializers import PharmacySerializer


class PharmacyNearbyView(ListAPIView):
    """GET /api/pharmacies/nearby/?lat=&lng=&neighborhood=

    lat/lng are optional; when given, results are sorted by distance and
    annotated with distance_km. neighborhood is an optional filter (used by
    the frontend's manual picker when geolocation is unavailable/denied).
    Every result is annotated with on_duty_today from the simulated
    rotation in duty.py.
    """

    serializer_class = PharmacySerializer

    def get_queryset(self):
        queryset = Pharmacy.objects.all()
        neighborhood = self.request.query_params.get("neighborhood")
        if neighborhood:
            queryset = queryset.filter(neighborhood__iexact=neighborhood)

        pharmacies = list(queryset)
        on_duty_ids = compute_on_duty_ids(Pharmacy.objects.all())
        for pharmacy in pharmacies:
            pharmacy.on_duty_today = pharmacy.id in on_duty_ids

        lat = self.request.query_params.get("lat")
        lng = self.request.query_params.get("lng")
        if lat is not None and lng is not None:
            try:
                lat, lng = float(lat), float(lng)
            except ValueError as exc:
                raise ValidationError("lat/lng must be numeric.") from exc
            for pharmacy in pharmacies:
                pharmacy.distance_km = haversine_km(lat, lng, pharmacy.latitude, pharmacy.longitude)
            pharmacies.sort(key=lambda p: p.distance_km)
        else:
            pharmacies.sort(key=lambda p: (p.neighborhood, p.name))

        return pharmacies

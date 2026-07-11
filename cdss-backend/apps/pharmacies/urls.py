from django.urls import path

from apps.pharmacies.views import PharmacyNearbyView

urlpatterns = [
    path("nearby/", PharmacyNearbyView.as_view(), name="pharmacy-nearby"),
]

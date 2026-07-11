from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health(_request):
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health, name="health"),
    path("api/auth/", include("apps.accounts.urls")),
    path("api/accounts/", include("apps.accounts.staff_urls")),
    path("api/", include("apps.patients.urls")),
    path("api/", include("apps.clinical.urls")),
    path("api/notifications/", include("apps.notifications.urls")),
    path("api/", include("apps.appointments.urls")),
    path("api/pharmacies/", include("apps.pharmacies.urls")),
    path("api/payments/", include("apps.payments.urls")),
]

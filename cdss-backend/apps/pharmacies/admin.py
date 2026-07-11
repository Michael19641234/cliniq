from django.contrib import admin

from apps.pharmacies.models import Pharmacy


@admin.register(Pharmacy)
class PharmacyAdmin(admin.ModelAdmin):
    list_display = ["name", "neighborhood", "phone", "is_24h"]
    list_filter = ["neighborhood", "is_24h"]
    search_fields = ["name", "neighborhood"]

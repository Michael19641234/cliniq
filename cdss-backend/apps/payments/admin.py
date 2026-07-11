from django.contrib import admin

from apps.payments.models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ["id", "patient", "provider", "amount_xaf", "status", "created_at"]
    list_filter = ["provider", "status"]

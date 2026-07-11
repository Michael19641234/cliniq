from django.db import models


class Pharmacy(models.Model):
    name = models.CharField(max_length=255)
    neighborhood = models.CharField(max_length=100)
    address = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=50, blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    is_24h = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "pharmacies"
        ordering = ["neighborhood", "name"]

    def __str__(self):
        return f"{self.name} ({self.neighborhood})"

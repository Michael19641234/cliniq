from django.urls import path
from rest_framework.routers import DefaultRouter

from apps.notifications.views import NotificationViewSet, PushPublicKeyView, PushSubscribeView

router = DefaultRouter()
router.register("", NotificationViewSet, basename="notification")

urlpatterns = [
    # Must come before router.urls: otherwise the router's <pk>/ pattern
    # would treat "push-public-key"/"push-subscribe" as a notification pk.
    path("push-public-key/", PushPublicKeyView.as_view(), name="push-public-key"),
    path("push-subscribe/", PushSubscribeView.as_view(), name="push-subscribe"),
] + router.urls

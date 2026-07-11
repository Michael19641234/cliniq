from django.conf import settings
from rest_framework import generics, mixins, status, viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.notifications.models import Notification, PushSubscription
from apps.notifications.serializers import NotificationSerializer, PushSubscriptionSerializer


class NotificationViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet):
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)


class PushPublicKeyView(APIView):
    """Public VAPID key -- not secret, safe to expose to any client so the
    frontend can subscribe via the browser's Push API."""

    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"public_key": settings.VAPID_PUBLIC_KEY})


class PushSubscribeView(generics.CreateAPIView):
    serializer_class = PushSubscriptionSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # update_or_create on endpoint: a browser resubscribing (e.g. after
        # clearing storage) shouldn't create a duplicate row.
        subscription, _ = PushSubscription.objects.update_or_create(
            endpoint=serializer.validated_data["endpoint"],
            defaults={**serializer.validated_data, "user": request.user},
        )
        return Response(PushSubscriptionSerializer(subscription).data, status=status.HTTP_201_CREATED)

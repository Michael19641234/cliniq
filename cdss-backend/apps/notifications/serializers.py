from rest_framework import serializers

from apps.notifications.models import Notification, PushSubscription


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "recipient", "message", "severity", "url", "is_read", "created_at"]
        read_only_fields = ["id", "recipient", "message", "severity", "url", "created_at"]


class PushSubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PushSubscription
        fields = ["id", "endpoint", "p256dh", "auth"]
        read_only_fields = ["id"]

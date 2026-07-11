"""
Sends Web Push notifications via pywebpush, using self-generated VAPID keys
(no third-party account -- see .env.example for how they were generated).
Additive to the existing chat polling in ChatBox.jsx: a failure here never
blocks the request that triggered it, and polling remains the reliable
fallback if push isn't set up or a subscription has expired.

Note: Web Push doesn't reach the installed Capacitor Android app (its
WebView has no service worker / PushManager support) -- notify() below also
writes an in-app Notification row so the app's notification bell surfaces
the same events once the user opens the app, independent of push delivery.
"""
import json
import logging

from django.conf import settings

logger = logging.getLogger(__name__)


def notify(user, title, body, url="/", severity=None):
    """Records an in-app Notification (for the bell/list, works everywhere
    including the installed Android app) and best-effort sends a Web Push
    (works in real browsers, not the installed app's WebView)."""
    from apps.notifications.models import Notification

    Notification.objects.create(
        recipient=user,
        message=f"{title}: {body}" if title else body,
        severity=severity or Notification.Severity.INFO,
        url=url,
    )
    send_push(user, title=title, body=body, url=url)


def send_push(user, title, body, url="/"):
    if not settings.VAPID_PRIVATE_KEY:
        return  # push not configured -- polling still covers delivery

    from pywebpush import WebPushException, webpush

    for subscription in user.push_subscriptions.all():
        try:
            webpush(
                subscription_info={
                    "endpoint": subscription.endpoint,
                    "keys": {"p256dh": subscription.p256dh, "auth": subscription.auth},
                },
                data=json.dumps({"title": title, "body": body, "url": url}),
                vapid_private_key=settings.VAPID_PRIVATE_KEY,
                vapid_claims={"sub": f"mailto:{settings.VAPID_CONTACT_EMAIL}"},
            )
        except WebPushException as exc:
            logger.info("Push delivery failed for subscription %s: %s", subscription.id, exc)
            if getattr(exc.response, "status_code", None) == 410:  # Gone -- subscription expired
                subscription.delete()

import apiClient from "./api/client";

// Converts the VAPID public key (base64url) into the Uint8Array format the
// Push API expects.
function urlBase64ToUint8Array(base64String) {
  const padding = "=".repeat((4 - (base64String.length % 4)) % 4);
  const base64 = (base64String + padding).replace(/-/g, "+").replace(/_/g, "/");
  const rawData = atob(base64);
  return Uint8Array.from([...rawData].map((c) => c.charCodeAt(0)));
}

/** Best-effort: subscribes this browser to Web Push and registers it with
 * the backend. Silently no-ops if push isn't supported, permission is
 * denied, or no VAPID key is configured -- chat polling covers delivery
 * either way, so failures here are never user-facing. */
export async function subscribeToPush() {
  if (!("serviceWorker" in navigator) || !("PushManager" in window)) return;

  try {
    const { data } = await apiClient.get("/notifications/push-public-key/");
    if (!data.public_key) return;

    const permission = await Notification.requestPermission();
    if (permission !== "granted") return;

    const registration = await navigator.serviceWorker.ready;
    const subscription = await registration.pushManager.subscribe({
      userVisibleOnly: true,
      applicationServerKey: urlBase64ToUint8Array(data.public_key),
    });

    const raw = subscription.toJSON();
    await apiClient.post("/notifications/push-subscribe/", {
      endpoint: raw.endpoint,
      p256dh: raw.keys.p256dh,
      auth: raw.keys.auth,
    });
  } catch {
    // Push is a best-effort enhancement -- polling remains the fallback.
  }
}

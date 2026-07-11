/* Tracks self-checks queued for background sync while offline (see the
 * backgroundSync runtimeCaching rule in vite.config.js, which does the real
 * durable queueing/replay). This module is purely a best-effort UI signal
 * -- Workbox can't tell the page when a queued request has actually been
 * replayed without a custom service worker, so "pending" here is cleared
 * optimistically a few seconds after connectivity returns, the same
 * silently-degrading style already used in push.js, not a guaranteed
 * sync tracker. */
const KEY = "cliniq_pending_self_checks";

export function addPendingSelfCheck() {
  const list = getPendingSelfChecks();
  list.push({ queuedAt: Date.now() });
  localStorage.setItem(KEY, JSON.stringify(list));
  window.dispatchEvent(new Event("cliniq:pending-self-checks-changed"));
}

export function getPendingSelfChecks() {
  try {
    return JSON.parse(localStorage.getItem(KEY) || "[]");
  } catch {
    return [];
  }
}

export function clearPendingSelfChecks() {
  localStorage.removeItem(KEY);
  window.dispatchEvent(new Event("cliniq:pending-self-checks-changed"));
}

/** Best-effort: once the browser reports it's back online, Background Sync
 * typically replays queued requests within a few seconds, so optimistically
 * clear the pending badge shortly after. Call once from Layout.jsx. */
export function watchForReconnect() {
  const handleOnline = () => {
    setTimeout(() => {
      if (getPendingSelfChecks().length > 0) clearPendingSelfChecks();
    }, 5000);
  };
  window.addEventListener("online", handleOnline);
  return () => window.removeEventListener("online", handleOnline);
}

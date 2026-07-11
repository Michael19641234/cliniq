import { useEffect, useRef, useState } from "react";

const JITSI_SCRIPT_SRC = "https://meet.jit.si/external_api.js";

function loadJitsiScript() {
  return new Promise((resolve, reject) => {
    if (window.JitsiMeetExternalAPI) {
      resolve();
      return;
    }
    const script = document.createElement("script");
    script.src = JITSI_SCRIPT_SRC;
    script.async = true;
    script.onload = resolve;
    script.onerror = reject;
    document.body.appendChild(script);
  });
}

/** Embeds a free Jitsi Meet room -- no account/API key needed. Room name is
 * a random per-appointment slug (see Appointment.video_room_slug) so rooms
 * aren't guessable/enumerable on Jitsi's public server. */
export default function VideoCall({ roomSlug, displayName }) {
  const containerRef = useRef(null);
  const apiRef = useRef(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;

    loadJitsiScript()
      .then(() => {
        if (cancelled || !containerRef.current) return;
        apiRef.current = new window.JitsiMeetExternalAPI("meet.jit.si", {
          roomName: `cliniq-${roomSlug}`,
          parentNode: containerRef.current,
          width: "100%",
          height: 480,
          userInfo: { displayName: displayName || "ClinIQ user" },
          configOverwrite: { prejoinPageEnabled: false },
        });
      })
      .catch(() => setError("Could not load the video call. Check your connection and try again."));

    return () => {
      cancelled = true;
      apiRef.current?.dispose();
    };
  }, [roomSlug, displayName]);

  if (error) return <p className="text-sm text-red-600">{error}</p>;

  return <div ref={containerRef} className="rounded-lg overflow-hidden border border-slate-200" />;
}

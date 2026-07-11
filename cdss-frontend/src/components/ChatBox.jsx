import { useEffect, useRef, useState } from "react";

import { appointmentsApi } from "../api/endpoints";
import { useAuth } from "../contexts/AuthContext.jsx";

const POLL_INTERVAL_MS = 4000;

export default function ChatBox({ appointmentId }) {
  const { user } = useAuth();
  const [messages, setMessages] = useState([]);
  const [draft, setDraft] = useState("");
  const [sending, setSending] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    let cancelled = false;

    async function poll() {
      try {
        const res = await appointmentsApi.listMessages(appointmentId);
        if (!cancelled) setMessages(res.data.results ?? res.data);
      } catch {
        // transient poll failure -- next tick will retry
      }
    }

    poll();
    const interval = setInterval(poll, POLL_INTERVAL_MS);
    return () => {
      cancelled = true;
      clearInterval(interval);
    };
  }, [appointmentId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages.length]);

  async function handleSend(e) {
    e.preventDefault();
    if (!draft.trim()) return;
    setSending(true);
    try {
      await appointmentsApi.sendMessage(appointmentId, draft.trim());
      setDraft("");
      const res = await appointmentsApi.listMessages(appointmentId);
      setMessages(res.data.results ?? res.data);
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="bg-white border border-slate-200 rounded-lg flex flex-col h-96">
      <div className="flex-1 overflow-y-auto p-4 space-y-2">
        {messages.length === 0 && <p className="text-sm text-slate-400">No messages yet -- say hello.</p>}
        {messages.map((m) => {
          const isSelf = m.sender === user?.id;
          return (
            <div key={m.id} className={`flex ${isSelf ? "justify-end" : "justify-start"}`}>
              <div
                className={`max-w-[75%] rounded-lg px-3 py-2 text-sm ${
                  isSelf ? "bg-blue-600 text-white" : "bg-slate-100 text-slate-800"
                }`}
              >
                {!isSelf && <p className="text-xs font-medium opacity-70 mb-0.5">{m.sender_name}</p>}
                <p>{m.body}</p>
              </div>
            </div>
          );
        })}
        <div ref={bottomRef} />
      </div>
      <form onSubmit={handleSend} className="border-t border-slate-200 p-3 flex gap-2">
        <input
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          placeholder="Type a message..."
          className="flex-1 rounded-md border border-slate-300 px-3 py-2 text-sm"
        />
        <button
          type="submit"
          disabled={sending || !draft.trim()}
          className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-sm font-medium rounded-md px-4 py-2"
        >
          Send
        </button>
      </form>
    </div>
  );
}

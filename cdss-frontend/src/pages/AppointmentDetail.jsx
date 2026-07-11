import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import { appointmentsApi, paymentsApi } from "../api/endpoints";
import ChatBox from "../components/ChatBox.jsx";
import VideoCall from "../components/VideoCall.jsx";
import { useAuth } from "../contexts/AuthContext.jsx";

const STATUS_BADGE = {
  PENDING: "bg-amber-100 text-amber-700",
  ACCEPTED: "bg-green-100 text-green-700",
  DECLINED: "bg-red-100 text-red-700",
  CANCELLED: "bg-slate-100 text-slate-500",
};

const DEFAULT_FEE_XAF = 5000;

export default function AppointmentDetail() {
  const { appointmentId } = useParams();
  const { user, role } = useAuth();
  const [appointment, setAppointment] = useState(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [showVideo, setShowVideo] = useState(false);
  const [payment, setPayment] = useState(null);
  const [paymentForm, setPaymentForm] = useState({ provider: "MTN_MOMO", phone_number: "", amount_xaf: DEFAULT_FEE_XAF });
  const [payingNow, setPayingNow] = useState(false);

  async function load() {
    const res = await appointmentsApi.list();
    const list = res.data.results ?? res.data;
    const found = list.find((a) => String(a.id) === appointmentId);
    setAppointment(found || null);
    setLoading(false);
  }

  async function loadPayment() {
    const res = await paymentsApi.list();
    const list = res.data.results ?? res.data;
    const existing = list.find((p) => String(p.appointment) === appointmentId);
    setPayment(existing || null);
  }

  useEffect(() => {
    load();
    if (role === "PATIENT") loadPayment();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [appointmentId]);

  async function respond(newStatus) {
    setBusy(true);
    try {
      await appointmentsApi.updateStatus(appointmentId, newStatus);
      await load();
    } finally {
      setBusy(false);
    }
  }

  async function simulatePayment(e) {
    e.preventDefault();
    setPayingNow(true);
    try {
      const response = await paymentsApi.create({ appointment: appointmentId, ...paymentForm });
      setPayment(response.data);
    } finally {
      setPayingNow(false);
    }
  }

  if (loading) return <p className="text-sm text-slate-400">Loading...</p>;
  if (!appointment) return <p className="text-sm text-red-600">Appointment not found.</p>;

  return (
    <div className="space-y-4 max-w-2xl">
      <div className="bg-white border border-slate-200 rounded-lg p-4">
        <div className="flex items-center justify-between">
          <div>
            <p className="font-semibold text-slate-800">
              {role === "PATIENT" ? appointment.doctor_name : appointment.patient_name}
            </p>
            <p className="text-xs text-slate-500">{new Date(appointment.requested_datetime).toLocaleString()}</p>
          </div>
          <span className={`text-xs font-medium rounded-full px-2.5 py-1 ${STATUS_BADGE[appointment.status]}`}>
            {appointment.status}
          </span>
        </div>
        {appointment.reason && <p className="text-sm text-slate-600 mt-2">{appointment.reason}</p>}

        {role === "DOCTOR" && appointment.status === "PENDING" && (
          <div className="flex gap-2 mt-3">
            <button
              onClick={() => respond("ACCEPTED")}
              disabled={busy}
              className="bg-green-600 hover:bg-green-700 disabled:opacity-50 text-white text-sm font-medium rounded-md px-3 py-1.5"
            >
              Accept
            </button>
            <button
              onClick={() => respond("DECLINED")}
              disabled={busy}
              className="bg-red-600 hover:bg-red-700 disabled:opacity-50 text-white text-sm font-medium rounded-md px-3 py-1.5"
            >
              Decline
            </button>
          </div>
        )}
        {role === "PATIENT" && appointment.status === "PENDING" && (
          <button
            onClick={() => respond("CANCELLED")}
            disabled={busy}
            className="mt-3 text-sm font-medium text-red-600 hover:text-red-800 border border-red-200 hover:bg-red-50 rounded-md px-3 py-1.5"
          >
            Cancel request
          </button>
        )}
      </div>

      {appointment.status === "ACCEPTED" && (
        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <div className="flex items-center justify-between">
            <h2 className="font-semibold text-slate-700">Video consultation</h2>
            {!showVideo && (
              <button
                onClick={() => {
                  setShowVideo(true);
                  appointmentsApi.notifyVideoCallStart(appointmentId).catch(() => {});
                }}
                className="bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-md px-3 py-1.5"
              >
                Join Video Call
              </button>
            )}
          </div>
          {showVideo && (
            <div className="mt-3">
              <VideoCall roomSlug={appointment.video_room_slug} displayName={user?.full_name || user?.email} />
            </div>
          )}
        </div>
      )}

      {appointment.status === "ACCEPTED" && role === "PATIENT" && (
        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <h2 className="font-semibold text-slate-700 mb-2">Consultation payment</h2>
          {payment ? (
            <p className="text-sm text-green-700">
              Paid {payment.amount_xaf} XAF via {payment.provider === "MTN_MOMO" ? "MTN Mobile Money" : "Orange Money"}.
            </p>
          ) : (
            <form onSubmit={simulatePayment} className="space-y-3">
              <div className="bg-amber-50 border border-amber-200 rounded-lg p-2 text-xs text-amber-800">
                Demo mode: no real charge will occur. This simulates the MTN MoMo / Orange Money flow.
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium text-slate-500 mb-1">Provider</label>
                  <select
                    value={paymentForm.provider}
                    onChange={(e) => setPaymentForm({ ...paymentForm, provider: e.target.value })}
                    className="w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm"
                  >
                    <option value="MTN_MOMO">MTN Mobile Money</option>
                    <option value="ORANGE_MONEY">Orange Money</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-500 mb-1">Amount (XAF)</label>
                  <input
                    type="number"
                    value={paymentForm.amount_xaf}
                    onChange={(e) => setPaymentForm({ ...paymentForm, amount_xaf: Number(e.target.value) })}
                    className="w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm"
                  />
                </div>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-500 mb-1">Phone number</label>
                <input
                  required
                  placeholder="+237 6XX XXX XXX"
                  value={paymentForm.phone_number}
                  onChange={(e) => setPaymentForm({ ...paymentForm, phone_number: e.target.value })}
                  className="w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm"
                />
              </div>
              <button
                type="submit"
                disabled={payingNow}
                className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-sm font-medium rounded-md px-4 py-2"
              >
                {payingNow ? "Processing..." : "Simulate Payment"}
              </button>
            </form>
          )}
        </div>
      )}

      <div>
        <h2 className="font-semibold text-slate-700 mb-2">Messages</h2>
        <ChatBox appointmentId={appointmentId} />
      </div>
    </div>
  );
}

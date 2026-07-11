import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { appointmentsApi } from "../api/endpoints";

const STATUS_BADGE = {
  PENDING: "bg-amber-100 text-amber-700",
  ACCEPTED: "bg-green-100 text-green-700",
  DECLINED: "bg-red-100 text-red-700",
  CANCELLED: "bg-slate-100 text-slate-500",
};

export default function DoctorAppointments() {
  const [appointments, setAppointments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState(null);

  async function load() {
    const res = await appointmentsApi.list();
    setAppointments(res.data.results ?? res.data);
    setLoading(false);
  }

  useEffect(() => {
    load();
  }, []);

  async function respond(id, status) {
    setBusyId(id);
    try {
      await appointmentsApi.updateStatus(id, status);
      await load();
    } finally {
      setBusyId(null);
    }
  }

  const pending = appointments.filter((a) => a.status === "PENDING");
  const others = appointments.filter((a) => a.status !== "PENDING");

  return (
    <div className="space-y-6 max-w-2xl">
      <h1 className="text-2xl font-bold text-slate-800">Appointment requests</h1>

      <div>
        <h2 className="font-semibold text-slate-700 mb-2">Pending ({pending.length})</h2>
        <div className="space-y-2">
          {loading && <p className="text-sm text-slate-400">Loading...</p>}
          {!loading && pending.length === 0 && <p className="text-sm text-slate-400">No pending requests.</p>}
          {pending.map((a) => (
            <div key={a.id} className="bg-white border border-slate-200 rounded-lg p-4">
              <div className="flex items-center justify-between">
                <p className="font-medium text-slate-800">{a.patient_name}</p>
                <span className={`text-xs font-medium rounded-full px-2.5 py-1 ${STATUS_BADGE[a.status]}`}>
                  {a.status}
                </span>
              </div>
              <p className="text-xs text-slate-500 mt-1">{new Date(a.requested_datetime).toLocaleString()}</p>
              {a.reason && <p className="text-sm text-slate-600 mt-1">{a.reason}</p>}
              <div className="flex gap-2 mt-3">
                <button
                  onClick={() => respond(a.id, "ACCEPTED")}
                  disabled={busyId === a.id}
                  className="bg-green-600 hover:bg-green-700 disabled:opacity-50 text-white text-sm font-medium rounded-md px-3 py-1.5"
                >
                  Accept
                </button>
                <button
                  onClick={() => respond(a.id, "DECLINED")}
                  disabled={busyId === a.id}
                  className="bg-red-600 hover:bg-red-700 disabled:opacity-50 text-white text-sm font-medium rounded-md px-3 py-1.5"
                >
                  Decline
                </button>
                <Link
                  to={`/appointments/${a.id}`}
                  className="text-sm font-medium text-blue-600 hover:text-blue-800 border border-blue-200 hover:bg-blue-50 rounded-md px-3 py-1.5"
                >
                  Message
                </Link>
              </div>
            </div>
          ))}
        </div>
      </div>

      {others.length > 0 && (
        <div>
          <h2 className="font-semibold text-slate-700 mb-2">Other appointments</h2>
          <div className="space-y-2">
            {others.map((a) => (
              <Link
                key={a.id}
                to={`/appointments/${a.id}`}
                className="block bg-white border border-slate-200 rounded-lg p-4 hover:border-blue-300"
              >
                <div className="flex items-center justify-between">
                  <p className="font-medium text-slate-800">{a.patient_name}</p>
                  <span className={`text-xs font-medium rounded-full px-2.5 py-1 ${STATUS_BADGE[a.status]}`}>
                    {a.status}
                  </span>
                </div>
                <p className="text-xs text-slate-500 mt-1">{new Date(a.requested_datetime).toLocaleString()}</p>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

import { useEffect, useState } from "react";

import { appointmentsApi } from "../api/endpoints";
import { useAuth } from "../contexts/AuthContext.jsx";

const WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
const emptyForm = { weekday: 0, start_time: "09:00", end_time: "12:00", slot_minutes: 30 };

export default function DoctorAvailabilityManager() {
  const { user } = useAuth();
  const [windows, setWindows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState(emptyForm);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);

  async function loadWindows() {
    setLoading(true);
    const response = await appointmentsApi.listAvailability(user.id);
    setWindows(response.data.results ?? response.data);
    setLoading(false);
  }

  useEffect(() => {
    loadWindows();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await appointmentsApi.addAvailability(user.id, form);
      setForm(emptyForm);
      await loadWindows();
    } catch {
      setError("Could not add that window. Make sure the start time is before the end time.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleRemove(id) {
    await appointmentsApi.removeAvailability(id);
    await loadWindows();
  }

  return (
    <div className="space-y-6 max-w-2xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">My calendar</h1>
        <p className="text-sm text-slate-500 mt-1">
          Set your recurring weekly hours. Patients booking with you will pick from real open slots and
          the appointment confirms automatically. Without any hours set, patients request a time and you
          accept or decline manually.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="bg-white border border-slate-200 rounded-lg p-4 space-y-3">
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Day</label>
            <select
              value={form.weekday}
              onChange={(e) => setForm({ ...form, weekday: Number(e.target.value) })}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            >
              {WEEKDAYS.map((day, i) => (
                <option key={day} value={i}>
                  {day}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Start</label>
            <input
              type="time"
              value={form.start_time}
              onChange={(e) => setForm({ ...form, start_time: e.target.value })}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">End</label>
            <input
              type="time"
              value={form.end_time}
              onChange={(e) => setForm({ ...form, end_time: e.target.value })}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Slot length</label>
            <select
              value={form.slot_minutes}
              onChange={(e) => setForm({ ...form, slot_minutes: Number(e.target.value) })}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            >
              <option value={15}>15 min</option>
              <option value={30}>30 min</option>
              <option value={60}>60 min</option>
            </select>
          </div>
        </div>
        {error && <p className="text-sm text-red-600">{error}</p>}
        <button
          type="submit"
          disabled={submitting}
          className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-sm font-medium rounded-md px-4 py-2"
        >
          {submitting ? "Adding..." : "Add window"}
        </button>
      </form>

      <div className="space-y-2">
        {loading && <p className="text-sm text-slate-400">Loading...</p>}
        {!loading && windows.length === 0 && (
          <p className="text-sm text-slate-400">No hours configured yet -- booking falls back to freeform requests.</p>
        )}
        {windows.map((w) => (
          <div key={w.id} className="bg-white border border-slate-200 rounded-lg p-3 flex items-center justify-between">
            <p className="text-sm text-slate-700">
              {w.weekday_display}: {w.start_time.slice(0, 5)}–{w.end_time.slice(0, 5)} ({w.slot_minutes} min slots)
            </p>
            <button onClick={() => handleRemove(w.id)} className="text-xs text-red-600 hover:text-red-800">
              Remove
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}

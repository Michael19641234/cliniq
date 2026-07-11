import { useEffect, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";

import { appointmentsApi, doctorsApi } from "../api/endpoints";
import FamilyMemberSelect from "../components/FamilyMemberSelect.jsx";

function defaultDateTime() {
  const d = new Date(Date.now() + 24 * 60 * 60 * 1000);
  d.setMinutes(0, 0, 0);
  return d.toISOString().slice(0, 16);
}

function nextNDates(n) {
  return Array.from({ length: n }, (_, i) => {
    const d = new Date();
    d.setDate(d.getDate() + i);
    return d.toISOString().slice(0, 10);
  });
}

export default function BookAppointment() {
  const location = useLocation();
  const navigate = useNavigate();
  const [patientId, setPatientId] = useState(null);
  const [doctors, setDoctors] = useState([]);
  const [doctorId, setDoctorId] = useState("");
  const [slotsByDate, setSlotsByDate] = useState({});
  const [loadingSlots, setLoadingSlots] = useState(false);
  const [selectedSlot, setSelectedSlot] = useState(null);
  const [datetime, setDatetime] = useState(defaultDateTime());
  const [reason, setReason] = useState(location.state?.reason || "");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const [done, setDone] = useState(false);

  useEffect(() => {
    doctorsApi.list().then((res) => {
      const list = res.data.results ?? res.data;
      setDoctors(list);
      if (list.length > 0) setDoctorId(String(list[0].id));
    });
  }, []);

  useEffect(() => {
    if (!doctorId) return;
    setLoadingSlots(true);
    setSelectedSlot(null);
    const dates = nextNDates(7);
    Promise.all(dates.map((date) => appointmentsApi.slots(doctorId, date).then((res) => [date, res.data.slots])))
      .then((results) => {
        const grouped = Object.fromEntries(results.filter(([, slots]) => slots.length > 0));
        setSlotsByDate(grouped);
        setLoadingSlots(false);
      });
  }, [doctorId]);

  const hasRealSlots = Object.keys(slotsByDate).length > 0;

  async function handleSubmit(e) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await appointmentsApi.create({
        patient: patientId,
        doctor: Number(doctorId),
        requested_datetime: hasRealSlots ? selectedSlot : new Date(datetime).toISOString(),
        reason,
        source_record: location.state?.recordId || null,
      });
      setDone(true);
    } catch {
      setError("Could not submit the appointment. That time may no longer be available -- please try again.");
    } finally {
      setSubmitting(false);
    }
  }

  if (done) {
    return (
      <div className="max-w-lg bg-white border border-slate-200 rounded-lg p-6 space-y-3">
        <h1 className="text-xl font-bold text-slate-800">
          {hasRealSlots ? "Appointment confirmed" : "Appointment requested"}
        </h1>
        <p className="text-sm text-slate-600">
          {hasRealSlots
            ? "Your slot is booked. You can message the doctor any time before your visit."
            : "Your request has been sent. The doctor will accept or decline it, and you can message them in the meantime."}
        </p>
        <button
          onClick={() => navigate("/appointments")}
          className="bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-md px-4 py-2"
        >
          View my appointments
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-lg">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">Book an appointment</h1>
        <p className="text-sm text-slate-500 mt-1">
          Request a time with a doctor. You can message them about your symptoms once it's sent.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="bg-white border border-slate-200 rounded-lg p-4 space-y-4">
        <FamilyMemberSelect value={patientId} onChange={setPatientId} />

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Doctor</label>
          <select
            required
            value={doctorId}
            onChange={(e) => setDoctorId(e.target.value)}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          >
            {doctors.map((d) => (
              <option key={d.id} value={d.id}>
                {d.full_name || d.email}
              </option>
            ))}
          </select>
          {doctors.length === 0 && <p className="text-xs text-slate-400 mt-1">No doctors available yet.</p>}
        </div>

        {loadingSlots ? (
          <p className="text-sm text-slate-400">Checking availability...</p>
        ) : hasRealSlots ? (
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">Pick an open time</label>
            <div className="space-y-3">
              {Object.entries(slotsByDate).map(([date, slots]) => (
                <div key={date}>
                  <p className="text-xs font-medium text-slate-500 mb-1">
                    {new Date(date).toLocaleDateString(undefined, { weekday: "long", month: "short", day: "numeric" })}
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {slots.map((slot) => (
                      <button
                        type="button"
                        key={slot}
                        onClick={() => setSelectedSlot(slot)}
                        className={`text-xs font-medium rounded-md px-2.5 py-1.5 border ${
                          selectedSlot === slot
                            ? "bg-blue-600 border-blue-600 text-white"
                            : "border-slate-300 text-slate-700 hover:bg-slate-50"
                        }`}
                      >
                        {new Date(slot).toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" })}
                      </button>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        ) : (
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Preferred date &amp; time</label>
            <input
              type="datetime-local"
              required
              value={datetime}
              onChange={(e) => setDatetime(e.target.value)}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
            <p className="text-xs text-slate-400 mt-1">
              This doctor hasn't set up a calendar yet -- your request will be sent for them to accept or decline.
            </p>
          </div>
        )}

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Reason for visit</label>
          <textarea
            value={reason}
            onChange={(e) => setReason(e.target.value)}
            rows={3}
            placeholder="Briefly describe what's going on..."
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          />
        </div>

        {error && <p className="text-sm text-red-600">{error}</p>}

        <button
          type="submit"
          disabled={submitting || doctors.length === 0 || (hasRealSlots && !selectedSlot)}
          className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-sm font-medium rounded-md px-4 py-2"
        >
          {submitting ? "Sending..." : hasRealSlots ? "Confirm booking" : "Request appointment"}
        </button>
      </form>
    </div>
  );
}

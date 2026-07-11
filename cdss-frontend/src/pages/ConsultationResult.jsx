import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import { clinicalApi } from "../api/endpoints";
import DiagnosisResultCard from "../components/DiagnosisResultCard.jsx";
import SHAPBarChart from "../components/SHAPBarChart.jsx";

const emptyMedication = { name: "", dosage: "", frequency: "", duration: "", instructions: "" };

export default function ConsultationResult() {
  const { recordId } = useParams();
  const [record, setRecord] = useState(null);
  const [loading, setLoading] = useState(true);
  const [notes, setNotes] = useState("");
  const [decision, setDecision] = useState(null);
  const [saving, setSaving] = useState(false);
  const [medications, setMedications] = useState([{ ...emptyMedication }]);
  const [prescriptionNotes, setPrescriptionNotes] = useState("");
  const [prescriptionSaving, setPrescriptionSaving] = useState(false);
  const [prescriptionIssued, setPrescriptionIssued] = useState(false);
  const [remindersEnabled, setRemindersEnabled] = useState(false);
  const [reminderTimesPerDay, setReminderTimesPerDay] = useState(2);
  const [reminderDurationDays, setReminderDurationDays] = useState(7);

  function updateMedication(index, field, value) {
    setMedications((prev) => prev.map((m, i) => (i === index ? { ...m, [field]: value } : m)));
  }

  function addMedicationRow() {
    setMedications((prev) => [...prev, { ...emptyMedication }]);
  }

  function removeMedicationRow(index) {
    setMedications((prev) => prev.filter((_, i) => i !== index));
  }

  async function issuePrescription(e) {
    e.preventDefault();
    setPrescriptionSaving(true);
    try {
      const cleaned = medications.filter((m) => m.name.trim());
      await clinicalApi.issuePrescription(recordId, {
        medications: cleaned,
        notes: prescriptionNotes,
        reminders_enabled: remindersEnabled,
        reminder_times_per_day: remindersEnabled ? reminderTimesPerDay : null,
        reminder_duration_days: remindersEnabled ? reminderDurationDays : null,
      });
      setPrescriptionIssued(true);
    } finally {
      setPrescriptionSaving(false);
    }
  }

  useEffect(() => {
    clinicalApi.getRecord(recordId).then((res) => {
      setRecord(res.data);
      setLoading(false);
    });
  }, [recordId]);

  async function submitDecision(action) {
    if (!record?.audit_log_id) return;
    setSaving(true);
    try {
      await clinicalApi.patchAudit(record.audit_log_id, {
        suggestion_accepted: action === "accept",
        physician_notes: `[${action.toUpperCase()}] ${notes}`.trim(),
        decision_timestamp: new Date().toISOString(),
      });
      setDecision(action);
    } finally {
      setSaving(false);
    }
  }

  if (loading) return <p className="text-sm text-slate-400">Loading diagnosis...</p>;
  if (!record) return <p className="text-sm text-red-600">Record not found.</p>;

  return (
    <div className="space-y-6 max-w-3xl">
      <h1 className="text-2xl font-bold text-slate-800">Diagnosis results</h1>
      <p className="text-sm text-slate-500">
        Consultation on {new Date(record.consultation_date).toLocaleString()}
        {record.source === "SELF_REPORTED" && (
          <span className="ml-2 text-xs font-medium rounded-full px-2 py-0.5 bg-purple-100 text-purple-700">
            Patient self-reported
          </span>
        )}
      </p>

      <div className="space-y-4">
        {record.diagnoses.map((diagnosis) => (
          <div key={diagnosis.id} className="space-y-2">
            <DiagnosisResultCard diagnosis={diagnosis} />
            {diagnosis.shap_values?.length > 0 && (
              <div className="bg-white border border-slate-200 rounded-lg p-4">
                <h4 className="text-xs font-semibold text-slate-500 mb-2 uppercase tracking-wide">
                  Top contributing factors
                </h4>
                <SHAPBarChart shapValues={diagnosis.shap_values} />
              </div>
            )}
          </div>
        ))}
      </div>

      {record.audit_log_id && (
      <div className="bg-white border border-slate-200 rounded-lg p-4 space-y-3">
        <h2 className="font-semibold text-slate-700">Physician decision</h2>
        <textarea
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          placeholder="Notes on this diagnosis..."
          className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          rows={3}
        />
        <div className="flex gap-2">
          <button
            onClick={() => submitDecision("accept")}
            disabled={saving}
            className="bg-green-600 hover:bg-green-700 disabled:opacity-50 text-white text-sm font-medium rounded-md px-4 py-2"
          >
            Accept
          </button>
          <button
            onClick={() => submitDecision("modify")}
            disabled={saving}
            className="bg-amber-500 hover:bg-amber-600 disabled:opacity-50 text-white text-sm font-medium rounded-md px-4 py-2"
          >
            Modify
          </button>
          <button
            onClick={() => submitDecision("reject")}
            disabled={saving}
            className="bg-red-600 hover:bg-red-700 disabled:opacity-50 text-white text-sm font-medium rounded-md px-4 py-2"
          >
            Reject
          </button>
        </div>
        {decision && <p className="text-sm text-slate-500">Decision recorded: {decision}.</p>}
      </div>
      )}

      {record.audit_log_id && (
        <div className="bg-white border border-slate-200 rounded-lg p-4 space-y-3">
          <h2 className="font-semibold text-slate-700">Issue prescription</h2>
          {prescriptionIssued ? (
            <p className="text-sm text-green-700">Prescription issued -- the patient can view and share it.</p>
          ) : (
            <form onSubmit={issuePrescription} className="space-y-3">
              {medications.map((med, i) => (
                <div key={i} className="grid grid-cols-2 sm:grid-cols-5 gap-2 items-end">
                  <input
                    placeholder="Medication name"
                    value={med.name}
                    onChange={(e) => updateMedication(i, "name", e.target.value)}
                    className="rounded-md border border-slate-300 px-2 py-1.5 text-sm col-span-2 sm:col-span-1"
                  />
                  <input
                    placeholder="Dosage (e.g. 500mg)"
                    value={med.dosage}
                    onChange={(e) => updateMedication(i, "dosage", e.target.value)}
                    className="rounded-md border border-slate-300 px-2 py-1.5 text-sm"
                  />
                  <input
                    placeholder="Frequency (e.g. 2x/day)"
                    value={med.frequency}
                    onChange={(e) => updateMedication(i, "frequency", e.target.value)}
                    className="rounded-md border border-slate-300 px-2 py-1.5 text-sm"
                  />
                  <input
                    placeholder="Duration (e.g. 7 days)"
                    value={med.duration}
                    onChange={(e) => updateMedication(i, "duration", e.target.value)}
                    className="rounded-md border border-slate-300 px-2 py-1.5 text-sm"
                  />
                  <button
                    type="button"
                    onClick={() => removeMedicationRow(i)}
                    className="text-xs text-red-600 hover:text-red-800"
                  >
                    Remove
                  </button>
                </div>
              ))}
              <button
                type="button"
                onClick={addMedicationRow}
                className="text-sm font-medium text-blue-600 hover:text-blue-800"
              >
                + Add another medication
              </button>
              <textarea
                value={prescriptionNotes}
                onChange={(e) => setPrescriptionNotes(e.target.value)}
                placeholder="Additional instructions for the patient..."
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
                rows={2}
              />
              <div className="border border-slate-200 rounded-md p-3 space-y-2">
                <label className="flex items-center gap-2 text-sm font-medium text-slate-700">
                  <input
                    type="checkbox"
                    checked={remindersEnabled}
                    onChange={(e) => setRemindersEnabled(e.target.checked)}
                  />
                  Send the patient dose reminders
                </label>
                {remindersEnabled && (
                  <div className="flex flex-wrap items-center gap-2 text-sm text-slate-600">
                    <span>Remind</span>
                    <input
                      type="number"
                      min={1}
                      max={6}
                      value={reminderTimesPerDay}
                      onChange={(e) => setReminderTimesPerDay(Number(e.target.value))}
                      className="w-16 rounded-md border border-slate-300 px-2 py-1 text-sm"
                    />
                    <span>time(s)/day for</span>
                    <input
                      type="number"
                      min={1}
                      max={30}
                      value={reminderDurationDays}
                      onChange={(e) => setReminderDurationDays(Number(e.target.value))}
                      className="w-16 rounded-md border border-slate-300 px-2 py-1 text-sm"
                    />
                    <span>day(s)</span>
                  </div>
                )}
              </div>
              <button
                type="submit"
                disabled={prescriptionSaving}
                className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-sm font-medium rounded-md px-4 py-2"
              >
                {prescriptionSaving ? "Issuing..." : "Issue prescription"}
              </button>
            </form>
          )}
        </div>
      )}
    </div>
  );
}

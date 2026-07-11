import { Stethoscope } from "lucide-react";
import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { clinicalApi } from "../api/endpoints";
import Button from "../components/Button.jsx";
import Card from "../components/Card.jsx";
import FamilyMemberSelect from "../components/FamilyMemberSelect.jsx";
import { SELF_CHECK_SYMPTOM_OPTIONS } from "../constants/clinicalOptions";
import { addPendingSelfCheck } from "../offlineQueue";

export default function PatientSelfCheck() {
  const navigate = useNavigate();
  const [patientId, setPatientId] = useState(null);
  const [symptoms, setSymptoms] = useState([]);
  const [vitals, setVitals] = useState({ temp_c: "", height_cm: "", weight_kg: "" });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const [queuedOffline, setQueuedOffline] = useState(false);

  function toggleSymptom(symptom) {
    setSymptoms((prev) => (prev.includes(symptom) ? prev.filter((s) => s !== symptom) : [...prev, symptom]));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    if (symptoms.length === 0) {
      setError("Please select at least one symptom.");
      return;
    }
    setSubmitting(true);
    setError(null);
    try {
      const vital_signs = Object.fromEntries(
        Object.entries(vitals)
          .filter(([, v]) => v !== "")
          .map(([k, v]) => [k, Number(v)])
      );
      const response = await clinicalApi.createRecord({
        patient: patientId,
        symptoms,
        lab_values: {},
        vital_signs,
      });
      navigate(`/self-check/${response.data.id}`);
    } catch (err) {
      if (err.request && !err.response) {
        // Network-level failure (no response reached at all) -- most likely
        // offline, in which case the backgroundSync runtimeCaching rule in
        // vite.config.js has already durably queued this exact request and
        // will replay it automatically once connectivity returns.
        addPendingSelfCheck();
        setQueuedOffline(true);
      } else {
        setError(err.response?.data?.detail || "Could not check your symptoms right now. Please try again.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  if (queuedOffline) {
    return (
      <Card className="max-w-2xl bg-amber-50 border-amber-200 space-y-2">
        <h1 className="text-lg font-semibold text-amber-800">You're offline</h1>
        <p className="text-sm text-amber-700">
          This self-check has been saved on your device and will be submitted automatically once you're back
          online -- no need to redo it.
        </p>
        <Button variant="ghost" size="sm" className="!px-0 text-brand-600" onClick={() => setQueuedOffline(false)}>
          Start another self-check
        </Button>
      </Card>
    );
  }

  return (
    <div className="space-y-6 max-w-2xl">
      <div className="flex items-center gap-3">
        <div className="bg-brand-50 text-brand-600 rounded-full p-2.5">
          <Stethoscope size={22} />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-slate-800">How are you feeling?</h1>
          <p className="text-sm text-slate-500 mt-1">
            Select everything you're experiencing. This gives you an approximate idea of what might be going
            on and how urgently to see a doctor -- it is not a diagnosis.
          </p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        <Card>
          <FamilyMemberSelect value={patientId} onChange={setPatientId} />
        </Card>

        <section>
          <h2 className="font-semibold text-slate-700 mb-2">Symptoms</h2>
          <Card className="grid grid-cols-2 sm:grid-cols-3 gap-2">
            {SELF_CHECK_SYMPTOM_OPTIONS.map((symptom) => (
              <label key={symptom} className="flex items-center gap-2 text-sm text-slate-600">
                <input
                  type="checkbox"
                  checked={symptoms.includes(symptom)}
                  onChange={() => toggleSymptom(symptom)}
                  className="rounded border-slate-300 text-brand-600 focus:ring-brand-500"
                />
                {symptom.replace(/_/g, " ")}
              </label>
            ))}
          </Card>
        </section>

        <section>
          <h2 className="font-semibold text-slate-700 mb-2">A few extra details (optional)</h2>
          <p className="text-xs text-slate-400 mb-2">Only fill these in if you can easily check them at home.</p>
          <Card className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-500 mb-1">Temperature (°C)</label>
              <input
                type="number"
                step="any"
                value={vitals.temp_c}
                onChange={(e) => setVitals({ ...vitals, temp_c: e.target.value })}
                className="w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm focus:border-brand-500 focus:ring-brand-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-500 mb-1">Height (cm)</label>
              <input
                type="number"
                step="any"
                value={vitals.height_cm}
                onChange={(e) => setVitals({ ...vitals, height_cm: e.target.value })}
                className="w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm focus:border-brand-500 focus:ring-brand-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-500 mb-1">Weight (kg)</label>
              <input
                type="number"
                step="any"
                value={vitals.weight_kg}
                onChange={(e) => setVitals({ ...vitals, weight_kg: e.target.value })}
                className="w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm focus:border-brand-500 focus:ring-brand-500"
              />
            </div>
          </Card>
        </section>

        {error && <p className="text-sm text-red-600">{error}</p>}

        <Button type="submit" size="lg" disabled={submitting} className="w-full sm:w-auto">
          {submitting ? "Checking..." : "Check my symptoms"}
        </Button>
      </form>
    </div>
  );
}

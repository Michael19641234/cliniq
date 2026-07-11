import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { clinicalApi } from "../api/endpoints";
import { LAB_OPTIONS, SYMPTOM_OPTIONS, VITAL_SIGN_OPTIONS } from "../constants/clinicalOptions";

export default function NewConsultation() {
  const { patientId } = useParams();
  const navigate = useNavigate();
  const [symptoms, setSymptoms] = useState([]);
  const [labValues, setLabValues] = useState({});
  const [vitalSigns, setVitalSigns] = useState({});
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);

  function toggleSymptom(symptom) {
    setSymptoms((prev) => (prev.includes(symptom) ? prev.filter((s) => s !== symptom) : [...prev, symptom]));
  }

  function updateLab(key, value) {
    setLabValues((prev) => ({ ...prev, [key]: value === "" ? undefined : Number(value) }));
  }

  function updateVital(key, value) {
    setVitalSigns((prev) => ({ ...prev, [key]: value === "" ? undefined : Number(value) }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      const cleanLabValues = Object.fromEntries(Object.entries(labValues).filter(([, v]) => v !== undefined));
      const cleanVitalSigns = Object.fromEntries(Object.entries(vitalSigns).filter(([, v]) => v !== undefined));
      const response = await clinicalApi.createRecord({
        patient: Number(patientId),
        symptoms,
        lab_values: cleanLabValues,
        vital_signs: cleanVitalSigns,
      });
      navigate(`/consultations/${response.data.id}`);
    } catch (err) {
      setError(err.response?.data?.detail || "Could not run diagnosis. Check the ML service is running.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="space-y-6 max-w-3xl">
      <h1 className="text-2xl font-bold text-slate-800">New consultation</h1>

      <form onSubmit={handleSubmit} className="space-y-6">
        <section>
          <h2 className="font-semibold text-slate-700 mb-2">Symptoms</h2>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 bg-white border border-slate-200 rounded-lg p-4">
            {SYMPTOM_OPTIONS.map((symptom) => (
              <label key={symptom} className="flex items-center gap-2 text-sm text-slate-600">
                <input
                  type="checkbox"
                  checked={symptoms.includes(symptom)}
                  onChange={() => toggleSymptom(symptom)}
                  className="rounded border-slate-300"
                />
                {symptom.replace(/_/g, " ")}
              </label>
            ))}
          </div>
        </section>

        <section>
          <h2 className="font-semibold text-slate-700 mb-2">Lab values</h2>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 bg-white border border-slate-200 rounded-lg p-4">
            {LAB_OPTIONS.map((lab) => (
              <div key={lab.key}>
                <label className="block text-xs font-medium text-slate-500 mb-1">
                  {lab.label} ({lab.unit})
                </label>
                <input
                  type="number"
                  step="any"
                  onChange={(e) => updateLab(lab.key, e.target.value)}
                  className="w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm"
                />
              </div>
            ))}
          </div>
        </section>

        <section>
          <h2 className="font-semibold text-slate-700 mb-2">Vital signs</h2>
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 bg-white border border-slate-200 rounded-lg p-4">
            {VITAL_SIGN_OPTIONS.map((vital) => (
              <div key={vital.key}>
                <label className="block text-xs font-medium text-slate-500 mb-1">
                  {vital.label} ({vital.unit})
                </label>
                <input
                  type="number"
                  step="any"
                  onChange={(e) => updateVital(vital.key, e.target.value)}
                  className="w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm"
                />
              </div>
            ))}
          </div>
        </section>

        {error && <p className="text-sm text-red-600">{error}</p>}

        <button
          type="submit"
          disabled={submitting}
          className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-medium rounded-md px-6 py-2.5 text-sm"
        >
          {submitting ? "Running diagnosis..." : "Run diagnosis"}
        </button>
      </form>
    </div>
  );
}

import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { clinicalApi } from "../api/endpoints";
import { SELF_CHECK_SYMPTOM_OPTIONS } from "../constants/clinicalOptions";

const URGENCY_STYLES = {
  IMMEDIATE: {
    banner: "bg-red-50 border-red-300 text-red-800",
    badge: "bg-red-600 text-white",
    title: "Seek care immediately",
  },
  WITHIN_24H: {
    banner: "bg-amber-50 border-amber-300 text-amber-800",
    badge: "bg-amber-500 text-white",
    title: "See a doctor within 24 hours",
  },
  ROUTINE: {
    banner: "bg-green-50 border-green-300 text-green-800",
    badge: "bg-green-600 text-white",
    title: "Routine -- follow up when convenient",
  },
};

const KNOWN_SYMPTOM_SET = new Set(SELF_CHECK_SYMPTOM_OPTIONS);

function readableFactors(shapValues) {
  return (shapValues || [])
    .filter((s) => KNOWN_SYMPTOM_SET.has(s.feature) && s.value > 0)
    .map((s) => s.feature.replace(/_/g, " "));
}

export default function PatientSelfCheckResult() {
  const { recordId } = useParams();
  const navigate = useNavigate();
  const [record, setRecord] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    clinicalApi.getRecord(recordId).then((res) => {
      setRecord(res.data);
      setLoading(false);
    });
  }, [recordId]);

  if (loading) return <p className="text-sm text-slate-400">Checking your symptoms...</p>;
  if (!record) return <p className="text-sm text-red-600">Could not load your result.</p>;

  const urgency = URGENCY_STYLES[record.urgency_level] || URGENCY_STYLES.ROUTINE;
  const topDiagnoses = record.diagnoses.slice(0, 3);
  const topLabel = topDiagnoses[0]?.disease_label;

  return (
    <div className="space-y-6 max-w-2xl">
      <div className={`border rounded-lg p-4 ${urgency.banner}`}>
        <div className="flex items-center gap-2 mb-1">
          <span className={`text-xs font-semibold rounded-full px-2.5 py-1 ${urgency.badge}`}>
            {urgency.title}
          </span>
        </div>
        <p className="text-sm">{record.urgency_message}</p>
      </div>

      <div className="bg-white border border-slate-200 rounded-lg p-4 text-sm text-slate-600">
        <strong className="text-slate-800">This is not a diagnosis.</strong> It's an approximate,
        AI-generated estimate based on the symptoms you entered. Only a clinician can confirm what's
        actually going on -- please follow up in person, especially if things don't improve or get worse.
      </div>

      <div className="flex flex-col sm:flex-row gap-3">
        <button
          onClick={() =>
            navigate("/book-appointment", {
              state: { reason: topLabel ? `Possible ${topLabel}: ${record.symptoms.join(", ")}` : "", recordId: record.id },
            })
          }
          className="flex-1 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-md px-4 py-3 text-sm text-center"
        >
          Book an appointment with a doctor
        </button>
        <Link
          to="/pharmacies"
          className="flex-1 bg-white border border-slate-300 hover:bg-slate-50 text-slate-700 font-medium rounded-md px-4 py-3 text-sm text-center"
        >
          Find nearest open pharmacy
        </Link>
      </div>

      <div>
        <h2 className="font-semibold text-slate-800 mb-2">Possible causes</h2>
        <div className="space-y-3">
          {topDiagnoses.map((d) => {
            const factors = readableFactors(d.shap_values);
            return (
              <div key={d.id} className="bg-white border border-slate-200 rounded-lg p-4">
                <p className="font-semibold text-slate-800">{d.disease_label}</p>
                {factors.length > 0 && (
                  <p className="text-xs text-slate-400 mt-0.5">Based on: {factors.join(", ")}</p>
                )}
                {d.treatment_pathway && (
                  <p className="text-sm text-slate-600 mt-2">{d.treatment_pathway}</p>
                )}
              </div>
            );
          })}
        </div>
      </div>

      <Link
        to="/self-check"
        className="inline-block text-sm font-medium text-blue-600 hover:text-blue-800 border border-blue-200 hover:bg-blue-50 rounded-md px-4 py-2"
      >
        Check different symptoms
      </Link>
    </div>
  );
}

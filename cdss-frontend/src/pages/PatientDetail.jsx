import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { patientsApi } from "../api/endpoints";
import { useAuth } from "../contexts/AuthContext.jsx";
import { downloadBlob } from "../utils/downloadFile";

const SOURCE_BADGE = {
  SELF_REPORTED: "bg-purple-100 text-purple-700",
  CLINICIAN: "bg-blue-100 text-blue-700",
};

const URGENCY_BADGE = {
  IMMEDIATE: "bg-red-100 text-red-700",
  WITHIN_24H: "bg-amber-100 text-amber-700",
  ROUTINE: "bg-slate-100 text-slate-600",
};

export default function PatientDetail() {
  const { patientId } = useParams();
  const { role } = useAuth();
  const [patient, setPatient] = useState(null);
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [downloadingBooklet, setDownloadingBooklet] = useState(false);

  useEffect(() => {
    Promise.all([patientsApi.get(patientId), patientsApi.history(patientId)]).then(([patientRes, historyRes]) => {
      setPatient(patientRes.data);
      setRecords(historyRes.data.results ?? historyRes.data);
      setLoading(false);
    });
  }, [patientId]);

  async function handleDownloadBooklet() {
    setDownloadingBooklet(true);
    try {
      const response = await patientsApi.downloadBooklet(patientId);
      downloadBlob(response.data, `cliniq-booklet-${patient.full_name.replace(/\s+/g, "_").toLowerCase()}.pdf`);
    } finally {
      setDownloadingBooklet(false);
    }
  }

  if (loading) return <p className="text-sm text-slate-400">Loading patient...</p>;
  if (!patient) return <p className="text-sm text-red-600">Patient not found.</p>;

  return (
    <div className="space-y-6 max-w-3xl">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">{patient.full_name}</h1>
          <p className="text-sm text-slate-500">
            {patient.age} yrs · {patient.gender}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={handleDownloadBooklet}
            disabled={downloadingBooklet}
            className="text-sm font-medium text-slate-600 hover:text-slate-800 border border-slate-300 hover:bg-slate-50 disabled:opacity-50 rounded-md px-3 py-1.5"
          >
            {downloadingBooklet ? "Preparing..." : "Download medical booklet"}
          </button>
          {(role === "DOCTOR" || role === "ADMIN") && (
            <Link
              to={`/patients/${patientId}/new-consultation`}
              className="text-sm font-medium text-blue-600 hover:text-blue-800 border border-blue-200 hover:bg-blue-50 rounded-md px-3 py-1.5"
            >
              New consultation
            </Link>
          )}
        </div>
      </div>

      {(patient.chronic_conditions?.length > 0 || patient.allergies?.length > 0) && (
        <div className="bg-white border border-slate-200 rounded-lg p-4 text-sm text-slate-600 space-y-1">
          {patient.chronic_conditions?.length > 0 && (
            <p>
              <span className="font-medium text-slate-700">Chronic conditions: </span>
              {patient.chronic_conditions.join(", ")}
            </p>
          )}
          {patient.allergies?.length > 0 && (
            <p>
              <span className="font-medium text-slate-700">Allergies: </span>
              {patient.allergies.join(", ")}
            </p>
          )}
        </div>
      )}

      <div>
        <h2 className="font-semibold text-slate-800 mb-2">Record history</h2>
        <div className="space-y-2">
          {records.length === 0 && <p className="text-sm text-slate-400">No records yet.</p>}
          {records.map((r) => (
            <Link
              key={r.id}
              to={`/consultations/${r.id}`}
              className="block bg-white border border-slate-200 rounded-lg p-3 hover:border-blue-300"
            >
              <div className="flex items-center justify-between">
                <p className="font-medium text-slate-800">{r.top_diagnosis_label || "Pending diagnosis"}</p>
                <div className="flex gap-2">
                  <span className={`text-xs font-medium rounded-full px-2 py-0.5 ${SOURCE_BADGE[r.source]}`}>
                    {r.source === "SELF_REPORTED" ? "Self-reported" : "Clinician"}
                  </span>
                  {r.urgency_level && (
                    <span className={`text-xs font-medium rounded-full px-2 py-0.5 ${URGENCY_BADGE[r.urgency_level]}`}>
                      {r.urgency_level.replace(/_/g, " ")}
                    </span>
                  )}
                </div>
              </div>
              <p className="text-xs text-slate-400 mt-1">{new Date(r.consultation_date).toLocaleString()}</p>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}

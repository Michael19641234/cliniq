import { Pill } from "lucide-react";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { clinicalApi } from "../api/endpoints";
import Button from "../components/Button.jsx";
import Card from "../components/Card.jsx";

export function formatPrescriptionSummary(prescription) {
  const lines = prescription.medications.map(
    (m) => `- ${m.name}${m.dosage ? ` ${m.dosage}` : ""}${m.frequency ? `, ${m.frequency}` : ""}${m.duration ? `, ${m.duration}` : ""}`
  );
  return `Prescription from ${prescription.doctor_name} (${new Date(prescription.issued_at).toLocaleDateString()}):\n${lines.join("\n")}${
    prescription.notes ? `\nNotes: ${prescription.notes}` : ""
  }`;
}

export default function MyPrescriptions() {
  const navigate = useNavigate();
  const [prescriptions, setPrescriptions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    clinicalApi.listPrescriptions().then((res) => {
      setPrescriptions(res.data.results ?? res.data);
      setLoading(false);
    });
  }, []);

  return (
    <div className="space-y-4 max-w-2xl">
      <h1 className="text-2xl font-bold text-slate-800">My prescriptions</h1>

      {loading && <p className="text-sm text-slate-400">Loading...</p>}
      {!loading && prescriptions.length === 0 && <p className="text-sm text-slate-400">No prescriptions yet.</p>}

      <div className="space-y-3">
        {prescriptions.map((p) => (
          <Card key={p.id}>
            <div className="flex items-center justify-between">
              <p className="font-semibold text-slate-800 flex items-center gap-2">
                <Pill size={16} className="text-brand-500" />
                {p.patient_name}
              </p>
              <p className="text-xs text-slate-400">{new Date(p.issued_at).toLocaleDateString()}</p>
            </div>
            <p className="text-xs text-slate-500 mb-2">Prescribed by {p.doctor_name}</p>
            <ul className="text-sm text-slate-700 list-disc list-inside space-y-0.5">
              {p.medications.map((m, i) => (
                <li key={i}>
                  {m.name}
                  {m.dosage && ` — ${m.dosage}`}
                  {m.frequency && `, ${m.frequency}`}
                  {m.duration && `, ${m.duration}`}
                </li>
              ))}
            </ul>
            {p.notes && <p className="text-sm text-slate-500 mt-2">{p.notes}</p>}
            {p.next_reminder && (
              <p className="text-xs text-brand-700 bg-brand-50 border border-brand-100 rounded-md px-2 py-1 mt-2 inline-block">
                Next reminder: {new Date(p.next_reminder).toLocaleString()}
              </p>
            )}
            <div>
              <Button
                variant="secondary"
                size="sm"
                className="mt-3"
                onClick={() => navigate("/pharmacies", { state: { prescriptionSummary: formatPrescriptionSummary(p) } })}
              >
                Send to pharmacy
              </Button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}

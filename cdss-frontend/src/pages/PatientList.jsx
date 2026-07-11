import { useEffect, useState } from "react";

import { patientsApi } from "../api/endpoints";
import PatientCard from "../components/PatientCard.jsx";
import { useAuth } from "../contexts/AuthContext.jsx";

const emptyForm = {
  full_name: "",
  date_of_birth: "",
  gender: "FEMALE",
  chronic_conditions: "",
  allergies: "",
  medications: "",
};

function toList(commaSeparated) {
  return commaSeparated
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
}

export default function PatientList() {
  const { role } = useAuth();
  const [patients, setPatients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(emptyForm);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);

  const canManage = role === "DOCTOR" || role === "ADMIN";

  async function loadPatients() {
    setLoading(true);
    const response = await patientsApi.list();
    setPatients(response.data.results ?? response.data);
    setLoading(false);
  }

  useEffect(() => {
    loadPatients();
  }, []);

  async function handleCreate(e) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await patientsApi.create({
        full_name: form.full_name,
        date_of_birth: form.date_of_birth,
        gender: form.gender,
        chronic_conditions: toList(form.chronic_conditions),
        allergies: toList(form.allergies),
        medications: toList(form.medications),
      });
      setForm(emptyForm);
      setShowForm(false);
      await loadPatients();
    } catch {
      setError("Could not create patient. Check the form fields.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-slate-800">Patients</h1>
        {canManage && (
          <button
            onClick={() => setShowForm((v) => !v)}
            className="bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-md px-4 py-2"
          >
            {showForm ? "Cancel" : "Add patient"}
          </button>
        )}
      </div>

      {showForm && (
        <form onSubmit={handleCreate} className="bg-white border border-slate-200 rounded-lg p-4 space-y-3">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Full name</label>
              <input
                required
                value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Date of birth</label>
              <input
                type="date"
                required
                value={form.date_of_birth}
                onChange={(e) => setForm({ ...form, date_of_birth: e.target.value })}
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Gender</label>
              <select
                value={form.gender}
                onChange={(e) => setForm({ ...form, gender: e.target.value })}
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              >
                <option value="FEMALE">Female</option>
                <option value="MALE">Male</option>
                <option value="OTHER">Other</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Chronic conditions</label>
              <input
                placeholder="comma separated"
                value={form.chronic_conditions}
                onChange={(e) => setForm({ ...form, chronic_conditions: e.target.value })}
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Allergies</label>
              <input
                placeholder="comma separated"
                value={form.allergies}
                onChange={(e) => setForm({ ...form, allergies: e.target.value })}
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Medications</label>
              <input
                placeholder="comma separated"
                value={form.medications}
                onChange={(e) => setForm({ ...form, medications: e.target.value })}
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
          </div>
          {error && <p className="text-sm text-red-600">{error}</p>}
          <button
            type="submit"
            disabled={submitting}
            className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-sm font-medium rounded-md px-4 py-2"
          >
            {submitting ? "Saving..." : "Save patient"}
          </button>
        </form>
      )}

      <div className="space-y-3">
        {loading && <p className="text-sm text-slate-400">Loading patients...</p>}
        {!loading && patients.length === 0 && <p className="text-sm text-slate-400">No patients yet.</p>}
        {patients.map((patient) => (
          <PatientCard key={patient.id} patient={patient} canConsult={canManage} />
        ))}
      </div>
    </div>
  );
}

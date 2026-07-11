import { useEffect, useState } from "react";

import { patientsApi } from "../api/endpoints";
import { downloadBlob } from "../utils/downloadFile";

const emptyForm = { full_name: "", date_of_birth: "", gender: "FEMALE" };

export default function Family() {
  const [members, setMembers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(emptyForm);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const [downloadingId, setDownloadingId] = useState(null);

  async function handleDownloadBooklet(member) {
    setDownloadingId(member.id);
    try {
      const response = await patientsApi.downloadBooklet(member.id);
      downloadBlob(response.data, `cliniq-booklet-${member.full_name.replace(/\s+/g, "_").toLowerCase()}.pdf`);
    } finally {
      setDownloadingId(null);
    }
  }

  async function loadMembers() {
    setLoading(true);
    const response = await patientsApi.mine();
    setMembers(response.data.results ?? response.data);
    setLoading(false);
  }

  useEffect(() => {
    loadMembers();
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await patientsApi.addDependent(form);
      setForm(emptyForm);
      setShowForm(false);
      await loadMembers();
    } catch {
      setError("Could not add family member. Check the form fields.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="space-y-4 max-w-2xl">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">Family</h1>
          <p className="text-sm text-slate-500 mt-1">
            Manage self-checks and appointments for yourself and dependents (e.g. your children).
          </p>
        </div>
        <button
          onClick={() => setShowForm((v) => !v)}
          className="bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-md px-4 py-2"
        >
          {showForm ? "Cancel" : "Add family member"}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleSubmit} className="bg-white border border-slate-200 rounded-lg p-4 space-y-3">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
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
          </div>
          {error && <p className="text-sm text-red-600">{error}</p>}
          <button
            type="submit"
            disabled={submitting}
            className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-sm font-medium rounded-md px-4 py-2"
          >
            {submitting ? "Saving..." : "Save"}
          </button>
        </form>
      )}

      <div className="space-y-2">
        {loading && <p className="text-sm text-slate-400">Loading...</p>}
        {!loading &&
          members.map((m) => (
            <div key={m.id} className="bg-white border border-slate-200 rounded-lg p-4 flex items-center justify-between">
              <div>
                <p className="font-medium text-slate-800">{m.full_name}</p>
                <p className="text-xs text-slate-500">
                  {m.age} yrs · {m.gender.charAt(0) + m.gender.slice(1).toLowerCase()}
                </p>
              </div>
              <div className="flex items-center gap-2">
                {m.is_primary && (
                  <span className="text-xs font-medium rounded-full px-2.5 py-1 bg-blue-100 text-blue-700">You</span>
                )}
                <button
                  onClick={() => handleDownloadBooklet(m)}
                  disabled={downloadingId === m.id}
                  className="text-xs font-medium text-slate-600 hover:text-slate-800 border border-slate-300 hover:bg-slate-50 disabled:opacity-50 rounded-md px-2.5 py-1"
                >
                  {downloadingId === m.id ? "Preparing..." : "Download booklet"}
                </button>
              </div>
            </div>
          ))}
      </div>
    </div>
  );
}

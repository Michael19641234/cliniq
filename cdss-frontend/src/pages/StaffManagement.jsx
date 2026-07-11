import { useEffect, useState } from "react";

import { staffApi } from "../api/endpoints";
import PasswordInput from "../components/PasswordInput.jsx";

const emptyForm = { email: "", password: "", full_name: "", role: "DOCTOR" };

export default function StaffManagement() {
  const [staff, setStaff] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState(emptyForm);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);

  async function loadStaff() {
    setLoading(true);
    const response = await staffApi.list();
    setStaff(response.data.results ?? response.data);
    setLoading(false);
  }

  useEffect(() => {
    loadStaff();
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await staffApi.create(form);
      setForm(emptyForm);
      await loadStaff();
    } catch (err) {
      const data = err.response?.data;
      setError(data?.email?.[0] || data?.password?.[0] || "Could not create account. Check the form fields.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">Staff management</h1>
        <p className="text-sm text-slate-500 mt-1">Create login credentials for doctors and nurses.</p>
      </div>

      <form onSubmit={handleSubmit} className="bg-white border border-slate-200 rounded-lg p-4 space-y-3">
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
            <label className="block text-sm font-medium text-slate-700 mb-1">Role</label>
            <select
              value={form.role}
              onChange={(e) => setForm({ ...form, role: e.target.value })}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            >
              <option value="DOCTOR">Doctor</option>
              <option value="NURSE">Nurse</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Email</label>
            <input
              type="email"
              required
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Temporary password</label>
            <PasswordInput
              required
              minLength={8}
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              autoComplete="new-password"
            />
          </div>
        </div>
        {error && <p className="text-sm text-red-600">{error}</p>}
        <button
          type="submit"
          disabled={submitting}
          className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-sm font-medium rounded-md px-4 py-2"
        >
          {submitting ? "Creating..." : "Create account"}
        </button>
      </form>

      <div>
        <h2 className="font-semibold text-slate-800 mb-2">Staff directory</h2>
        {loading ? (
          <p className="text-sm text-slate-400">Loading...</p>
        ) : (
          <div className="bg-white border border-slate-200 rounded-lg overflow-hidden">
            <table className="w-full text-left">
              <thead className="bg-slate-50 border-b border-slate-200">
                <tr>
                  <th className="px-3 py-2 text-xs font-semibold text-slate-500 uppercase">Name</th>
                  <th className="px-3 py-2 text-xs font-semibold text-slate-500 uppercase">Email</th>
                  <th className="px-3 py-2 text-xs font-semibold text-slate-500 uppercase">Role</th>
                </tr>
              </thead>
              <tbody>
                {staff.map((s) => (
                  <tr key={s.id} className="border-b border-slate-100">
                    <td className="px-3 py-2 text-sm text-slate-700">{s.full_name}</td>
                    <td className="px-3 py-2 text-sm text-slate-700">{s.email}</td>
                    <td className="px-3 py-2 text-sm text-slate-500">{s.role}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {staff.length === 0 && <p className="text-sm text-slate-400 p-4">No staff accounts yet.</p>}
          </div>
        )}
      </div>
    </div>
  );
}

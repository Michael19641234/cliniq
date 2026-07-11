import { useEffect, useState } from "react";

import { clinicalApi } from "../api/endpoints";
import AuditRow from "../components/AuditRow.jsx";

function toCSV(rows) {
  const headers = ["id", "record", "patient_name", "doctor_email", "top_diagnosis_label", "suggestion_accepted", "physician_notes", "decision_timestamp"];
  const lines = [headers.join(",")];
  for (const row of rows) {
    lines.push(
      headers
        .map((h) => `"${String(row[h] ?? "").replace(/"/g, '""')}"`)
        .join(",")
    );
  }
  return lines.join("\n");
}

function downloadCSV(csv) {
  const blob = new Blob([csv], { type: "text/csv" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `cliniq_audit_log_${new Date().toISOString().slice(0, 10)}.csv`;
  a.click();
  URL.revokeObjectURL(url);
}

export default function AuditLog() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    clinicalApi.listAuditLogs().then((res) => {
      setLogs(res.data.results ?? res.data);
      setLoading(false);
    });
  }, []);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-slate-800">Audit log</h1>
        <button
          onClick={() => downloadCSV(toCSV(logs))}
          disabled={logs.length === 0}
          className="bg-slate-800 hover:bg-slate-900 disabled:opacity-50 text-white text-sm font-medium rounded-md px-4 py-2"
        >
          Export CSV
        </button>
      </div>

      {loading ? (
        <p className="text-sm text-slate-400">Loading audit log...</p>
      ) : (
        <div className="bg-white border border-slate-200 rounded-lg overflow-hidden">
          <table className="w-full text-left">
            <thead className="bg-slate-50 border-b border-slate-200">
              <tr>
                <th className="px-3 py-2 text-xs font-semibold text-slate-500 uppercase">Record</th>
                <th className="px-3 py-2 text-xs font-semibold text-slate-500 uppercase">Doctor</th>
                <th className="px-3 py-2 text-xs font-semibold text-slate-500 uppercase">Top diagnosis</th>
                <th className="px-3 py-2 text-xs font-semibold text-slate-500 uppercase">Decision</th>
                <th className="px-3 py-2 text-xs font-semibold text-slate-500 uppercase">Decided at</th>
                <th className="px-3 py-2 text-xs font-semibold text-slate-500 uppercase">Notes</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <AuditRow key={log.id} auditLog={log} />
              ))}
            </tbody>
          </table>
          {logs.length === 0 && <p className="text-sm text-slate-400 p-4">No audit entries yet.</p>}
        </div>
      )}
    </div>
  );
}

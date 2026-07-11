import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { clinicalApi, notificationsApi, patientsApi } from "../api/endpoints";
import Card from "../components/Card.jsx";
import { useAuth } from "../contexts/AuthContext.jsx";

const URGENCY_LABELS = {
  ROUTINE: "Routine",
  WITHIN_24H: "Within 24h",
  IMMEDIATE: "Immediate",
};

const URGENCY_COLORS = {
  ROUTINE: "bg-emerald-400",
  WITHIN_24H: "bg-amber-400",
  IMMEDIATE: "bg-red-400",
};

function AnalyticsBar({ label, count, maxCount, colorClass = "bg-brand-400" }) {
  const widthPct = maxCount > 0 ? (count / maxCount) * 100 : 0;
  return (
    <div className="flex items-center gap-2 text-xs">
      <span className="w-32 truncate text-slate-600" title={label}>
        {label}
      </span>
      <div className="flex-1 bg-slate-100 rounded h-3 relative overflow-hidden">
        <div className={`h-3 rounded ${colorClass}`} style={{ width: `${widthPct}%` }} />
      </div>
      <span className="w-8 text-right font-mono text-slate-600">{count}</span>
    </div>
  );
}

export default function Dashboard() {
  const { user, role } = useAuth();
  const [patients, setPatients] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const canSeeAnalytics = role === "DOCTOR" || role === "ADMIN";

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [patientsRes, notificationsRes, analyticsRes] = await Promise.all([
          patientsApi.list(),
          notificationsApi.list(),
          canSeeAnalytics ? clinicalApi.analytics() : Promise.resolve(null),
        ]);
        if (cancelled) return;
        setPatients(patientsRes.data.results ?? patientsRes.data);
        setNotifications(notificationsRes.data.results ?? notificationsRes.data);
        if (analyticsRes) setAnalytics(analyticsRes.data);
      } catch {
        if (!cancelled) setError("Could not load dashboard data.");
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, [canSeeAnalytics]);

  const criticalNotifications = notifications.filter((n) => n.severity === "CRITICAL" && !n.is_read);

  const urgencyEntries = analytics
    ? Object.entries(analytics.urgency_breakdown).sort(([a], [b]) => a.localeCompare(b))
    : [];
  const maxUrgencyCount = Math.max(0, ...urgencyEntries.map(([, count]) => count));
  const maxDiagnosisCount = analytics ? Math.max(0, ...analytics.diagnosis_trends.map((d) => d.count)) : 0;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">Welcome, {user?.full_name || user?.email}</h1>
        <p className="text-slate-500 text-sm">Here's what's happening across your patients today.</p>
      </div>

      {error && <p className="text-red-600 text-sm">{error}</p>}

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <Card>
          <p className="text-sm text-slate-500">Total patients</p>
          <p className="text-3xl font-bold text-slate-800">{loading ? "…" : patients.length}</p>
        </Card>
        <Card>
          <p className="text-sm text-slate-500">Unread notifications</p>
          <p className="text-3xl font-bold text-slate-800">{loading ? "…" : notifications.filter((n) => !n.is_read).length}</p>
        </Card>
        <Card>
          <p className="text-sm text-slate-500">Critical alerts</p>
          <p className="text-3xl font-bold text-red-600">{loading ? "…" : criticalNotifications.length}</p>
        </Card>
      </div>

      {criticalNotifications.length > 0 && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <h2 className="font-semibold text-red-800 mb-2">Critical lab alerts</h2>
          <ul className="space-y-1">
            {criticalNotifications.map((n) => (
              <li key={n.id} className="text-sm text-red-700">
                {n.message}
              </li>
            ))}
          </ul>
        </div>
      )}

      {canSeeAnalytics && analytics && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <Card>
            <h2 className="font-semibold text-slate-800 mb-3">Urgency breakdown</h2>
            {urgencyEntries.length === 0 ? (
              <p className="text-sm text-slate-400">No records yet.</p>
            ) : (
              <div className="space-y-2">
                {urgencyEntries.map(([level, count]) => (
                  <AnalyticsBar
                    key={level}
                    label={URGENCY_LABELS[level] || level}
                    count={count}
                    maxCount={maxUrgencyCount}
                    colorClass={URGENCY_COLORS[level] || "bg-brand-400"}
                  />
                ))}
              </div>
            )}
          </Card>
          <Card>
            <h2 className="font-semibold text-slate-800 mb-3">Diagnosis trends</h2>
            {analytics.diagnosis_trends.length === 0 ? (
              <p className="text-sm text-slate-400">No diagnoses recorded yet.</p>
            ) : (
              <div className="space-y-2">
                {analytics.diagnosis_trends.map((d) => (
                  <AnalyticsBar
                    key={d.disease_label}
                    label={d.disease_label}
                    count={d.count}
                    maxCount={maxDiagnosisCount}
                  />
                ))}
              </div>
            )}
          </Card>
        </div>
      )}

      <div className="flex items-center justify-between">
        <h2 className="font-semibold text-slate-800">Patient queue</h2>
        <Link to="/patients" className="text-sm text-brand-600 hover:text-brand-800 font-medium">
          View all patients →
        </Link>
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {patients.slice(0, 6).map((patient) => (
          <Card key={patient.id} className="p-3">
            <p className="font-medium text-slate-800">{patient.full_name}</p>
            <p className="text-xs text-slate-500">
              {patient.age} yrs · {patient.gender}
            </p>
          </Card>
        ))}
        {!loading && patients.length === 0 && (
          <p className="text-sm text-slate-400 col-span-2">No patients yet.</p>
        )}
      </div>

      {role === "NURSE" && (
        <p className="text-xs text-slate-400">You have read-only access to patient records.</p>
      )}
    </div>
  );
}

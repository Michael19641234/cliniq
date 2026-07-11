import { Calendar, MapPin, Pill, Stethoscope, Users } from "lucide-react";
import { useEffect, useState } from "react";
import { NavLink, Outlet } from "react-router-dom";

import { useAuth } from "../contexts/AuthContext.jsx";
import { getPendingSelfChecks, watchForReconnect } from "../offlineQueue";
import NotificationBell from "./NotificationBell.jsx";
import { subscribeToPush } from "../push.js";

const linkClasses = ({ isActive }) =>
  `px-3 py-2 rounded-md text-sm font-medium ${
    isActive ? "bg-brand-600 text-white" : "text-slate-600 hover:bg-slate-100"
  }`;

const PATIENT_TABS = [
  { to: "/self-check", end: true, label: "Self-check", icon: Stethoscope },
  { to: "/appointments", label: "Appointments", icon: Calendar },
  { to: "/pharmacies", label: "Pharmacy", icon: MapPin },
  { to: "/family", label: "Family", icon: Users },
  { to: "/prescriptions", label: "Meds", icon: Pill },
];

const tabClasses = ({ isActive }) =>
  `flex flex-col items-center justify-center gap-0.5 flex-1 py-2 text-[11px] font-medium ${
    isActive ? "text-brand-600" : "text-slate-400"
  }`;

export default function Layout() {
  const { user, role, logout } = useAuth();
  const [pendingCount, setPendingCount] = useState(getPendingSelfChecks().length);

  useEffect(() => {
    subscribeToPush();
  }, []);

  useEffect(() => {
    const refresh = () => setPendingCount(getPendingSelfChecks().length);
    window.addEventListener("cliniq:pending-self-checks-changed", refresh);
    const stopWatching = watchForReconnect();
    return () => {
      window.removeEventListener("cliniq:pending-self-checks-changed", refresh);
      stopWatching();
    };
  }, []);

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="bg-white border-b border-slate-200">
        <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-6">
            <span className="text-lg font-bold text-brand-600">ClinIQ</span>
            <nav className={`gap-1 ${role === "PATIENT" ? "hidden sm:flex" : "flex"}`}>
              {role === "PATIENT" ? (
                <>
                  <NavLink to="/self-check" end className={linkClasses}>
                    Self-check
                  </NavLink>
                  <NavLink to="/appointments" className={linkClasses}>
                    Appointments
                  </NavLink>
                  <NavLink to="/pharmacies" className={linkClasses}>
                    Find Pharmacy
                  </NavLink>
                  <NavLink to="/family" className={linkClasses}>
                    Family
                  </NavLink>
                  <NavLink to="/prescriptions" className={linkClasses}>
                    Prescriptions
                  </NavLink>
                </>
              ) : (
                <>
                  <NavLink to="/" end className={linkClasses}>
                    Dashboard
                  </NavLink>
                  <NavLink to="/patients" className={linkClasses}>
                    Patients
                  </NavLink>
                  {role === "DOCTOR" && (
                    <>
                      <NavLink to="/appointments" className={linkClasses}>
                        Appointments
                      </NavLink>
                      <NavLink to="/availability" className={linkClasses}>
                        My Calendar
                      </NavLink>
                    </>
                  )}
                  {role === "ADMIN" && (
                    <>
                      <NavLink to="/audit" className={linkClasses}>
                        Audit Log
                      </NavLink>
                      <NavLink to="/admin/staff" className={linkClasses}>
                        Manage Staff
                      </NavLink>
                    </>
                  )}
                </>
              )}
            </nav>
          </div>
          <div className="flex items-center gap-3">
            <NotificationBell />
            {pendingCount > 0 && (
              <span
                className="text-xs font-medium text-amber-700 bg-amber-100 border border-amber-200 rounded-full px-2 py-1"
                title="Saved on this device, will submit automatically once you're back online"
              >
                {pendingCount} self-check{pendingCount > 1 ? "s" : ""} pending sync
              </span>
            )}
            <span className="text-sm text-slate-500">
              {user?.full_name || user?.email} <span className="text-slate-400">({role})</span>
            </span>
            <button
              onClick={logout}
              className="text-sm text-slate-500 hover:text-slate-800 border border-slate-300 rounded-md px-3 py-1"
            >
              Log out
            </button>
          </div>
        </div>
      </header>
      <main className={`max-w-6xl mx-auto px-4 py-6 ${role === "PATIENT" ? "pb-24 sm:pb-6" : ""}`}>
        <Outlet />
      </main>

      {role === "PATIENT" && (
        <nav className="sm:hidden fixed bottom-0 inset-x-0 bg-white border-t border-slate-200 flex pb-[env(safe-area-inset-bottom)] z-20">
          {PATIENT_TABS.map(({ to, end, label, icon: Icon }) => (
            <NavLink key={to} to={to} end={end} className={tabClasses}>
              <Icon size={20} strokeWidth={2} />
              {label}
            </NavLink>
          ))}
        </nav>
      )}
    </div>
  );
}

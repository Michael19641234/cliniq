import { Calendar } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { appointmentsApi } from "../api/endpoints";
import Button from "../components/Button.jsx";
import Card from "../components/Card.jsx";

const STATUS_BADGE = {
  PENDING: "bg-amber-100 text-amber-700",
  ACCEPTED: "bg-green-100 text-green-700",
  DECLINED: "bg-red-100 text-red-700",
  CANCELLED: "bg-slate-100 text-slate-500",
};

export default function MyAppointments() {
  const [appointments, setAppointments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    appointmentsApi.list().then((res) => {
      setAppointments(res.data.results ?? res.data);
      setLoading(false);
    });
  }, []);

  return (
    <div className="space-y-4 max-w-2xl">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-slate-800">My appointments</h1>
        <Link to="/book-appointment">
          <Button size="sm">Book new</Button>
        </Link>
      </div>

      {loading ? (
        <p className="text-sm text-slate-400">Loading...</p>
      ) : (
        <div className="space-y-2">
          {appointments.length === 0 && <p className="text-sm text-slate-400">No appointments yet.</p>}
          {appointments.map((a) => (
            <Link key={a.id} to={`/appointments/${a.id}`} className="block">
              <Card className="hover:border-brand-300 transition-colors">
                <div className="flex items-center justify-between">
                  <p className="font-medium text-slate-800 flex items-center gap-2">
                    <Calendar size={16} className="text-brand-500" />
                    {a.doctor_name}
                  </p>
                  <span className={`text-xs font-medium rounded-full px-2.5 py-1 ${STATUS_BADGE[a.status]}`}>
                    {a.status}
                  </span>
                </div>
                <p className="text-xs text-slate-500 mt-1">{new Date(a.requested_datetime).toLocaleString()}</p>
                {a.reason && <p className="text-sm text-slate-600 mt-1">{a.reason}</p>}
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}

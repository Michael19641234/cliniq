import { Link } from "react-router-dom";

export default function PatientCard({ patient, canConsult }) {
  return (
    <div className="bg-white border border-slate-200 rounded-lg p-4 flex items-center justify-between">
      <Link to={`/patients/${patient.id}`} className="flex-1">
        <p className="font-semibold text-slate-800 hover:text-blue-700">{patient.full_name}</p>
        <p className="text-sm text-slate-500">
          {patient.age} yrs · {patient.gender.charAt(0) + patient.gender.slice(1).toLowerCase()}
        </p>
        {patient.chronic_conditions?.length > 0 && (
          <p className="text-xs text-slate-400 mt-1">
            Chronic: {patient.chronic_conditions.join(", ")}
          </p>
        )}
      </Link>
      {canConsult && (
        <Link
          to={`/patients/${patient.id}/new-consultation`}
          className="text-sm font-medium text-blue-600 hover:text-blue-800 border border-blue-200 hover:bg-blue-50 rounded-md px-3 py-1.5"
        >
          New consultation
        </Link>
      )}
    </div>
  );
}

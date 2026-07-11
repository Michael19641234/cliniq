function decisionBadge(accepted) {
  if (accepted === true) return { label: "Accepted", classes: "bg-green-100 text-green-700" };
  if (accepted === false) return { label: "Rejected/Modified", classes: "bg-red-100 text-red-700" };
  return { label: "Pending", classes: "bg-slate-100 text-slate-600" };
}

export default function AuditRow({ auditLog }) {
  const badge = decisionBadge(auditLog.suggestion_accepted);
  return (
    <tr className="border-b border-slate-100">
      <td className="px-3 py-2 text-sm text-slate-700">#{auditLog.record}</td>
      <td className="px-3 py-2 text-sm text-slate-700">{auditLog.doctor_email ?? auditLog.doctor}</td>
      <td className="px-3 py-2 text-sm text-slate-700">{auditLog.top_diagnosis_label ?? auditLog.top_diagnosis}</td>
      <td className="px-3 py-2">
        <span className={`text-xs font-medium rounded-full px-2.5 py-1 ${badge.classes}`}>{badge.label}</span>
      </td>
      <td className="px-3 py-2 text-sm text-slate-500">
        {auditLog.decision_timestamp ? new Date(auditLog.decision_timestamp).toLocaleString() : "—"}
      </td>
      <td className="px-3 py-2 text-sm text-slate-500">{auditLog.physician_notes}</td>
    </tr>
  );
}

function confidenceBadge(probability) {
  if (probability >= 0.5) return { label: "High confidence", classes: "bg-red-100 text-red-700" };
  if (probability >= 0.2) return { label: "Moderate confidence", classes: "bg-amber-100 text-amber-700" };
  return { label: "Low confidence", classes: "bg-slate-100 text-slate-600" };
}

export default function DiagnosisResultCard({ diagnosis }) {
  const badge = confidenceBadge(diagnosis.probability_score);
  const pct = Math.round(diagnosis.probability_score * 100);

  return (
    <div className="bg-white border border-slate-200 rounded-lg p-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-xs text-slate-400 font-medium">Rank #{diagnosis.rank}</p>
          <h3 className="text-lg font-semibold text-slate-800">{diagnosis.disease_label}</h3>
          <p className="text-xs text-slate-400">ICD-10: {diagnosis.icd10_code}</p>
        </div>
        <span className={`text-xs font-medium rounded-full px-2.5 py-1 ${badge.classes}`}>{badge.label}</span>
      </div>

      <div className="mt-3">
        <div className="flex items-center justify-between text-xs text-slate-500 mb-1">
          <span>Probability</span>
          <span>{pct}%</span>
        </div>
        <div className="w-full bg-slate-100 rounded-full h-2">
          <div className="bg-blue-600 h-2 rounded-full" style={{ width: `${pct}%` }} />
        </div>
      </div>

      {diagnosis.treatment_pathway && (
        <p className="mt-3 text-sm text-slate-600 border-t border-slate-100 pt-3">
          <span className="font-medium text-slate-700">Treatment pathway: </span>
          {diagnosis.treatment_pathway}
        </p>
      )}
    </div>
  );
}

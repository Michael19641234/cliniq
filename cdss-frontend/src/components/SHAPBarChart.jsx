export default function SHAPBarChart({ shapValues }) {
  if (!shapValues?.length) return null;

  const maxAbs = Math.max(...shapValues.map((s) => Math.abs(s.value)), 0.001);

  return (
    <div className="space-y-2">
      {shapValues.map((s) => {
        const widthPct = (Math.abs(s.value) / maxAbs) * 100;
        const positive = s.value >= 0;
        return (
          <div key={s.feature} className="flex items-center gap-2 text-xs">
            <span className="w-40 truncate text-slate-600" title={s.feature}>
              {s.feature}
            </span>
            <div className="flex-1 bg-slate-100 rounded h-3 relative overflow-hidden">
              <div
                className={`h-3 rounded ${positive ? "bg-red-400" : "bg-blue-400"}`}
                style={{ width: `${widthPct}%` }}
              />
            </div>
            <span className={`w-14 text-right font-mono ${positive ? "text-red-600" : "text-blue-600"}`}>
              {s.value.toFixed(2)}
            </span>
          </div>
        );
      })}
      <p className="text-xs text-slate-400 pt-1">
        <span className="text-red-500">Red</span> pushes toward this diagnosis,{" "}
        <span className="text-blue-500">blue</span> pushes away from it.
      </p>
    </div>
  );
}

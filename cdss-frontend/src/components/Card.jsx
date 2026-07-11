export default function Card({ className = "", children, ...props }) {
  return (
    <div
      className={`bg-white border border-slate-200 rounded-card shadow-sm shadow-slate-200/50 p-4 ${className}`}
      {...props}
    >
      {children}
    </div>
  );
}

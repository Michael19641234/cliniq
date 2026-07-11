const VARIANTS = {
  primary: "bg-brand-600 hover:bg-brand-700 text-white shadow-sm shadow-brand-600/20",
  secondary: "bg-white hover:bg-slate-50 text-slate-700 border border-slate-300",
  ghost: "bg-transparent hover:bg-slate-100 text-slate-600",
  danger: "bg-red-600 hover:bg-red-700 text-white",
};

const SIZES = {
  sm: "text-xs px-3 py-1.5",
  md: "text-sm px-4 py-2.5",
  lg: "text-base px-5 py-3",
};

export default function Button({
  variant = "primary",
  size = "md",
  className = "",
  children,
  ...props
}) {
  return (
    <button
      className={`inline-flex items-center justify-center gap-2 font-medium rounded-xl transition-colors disabled:opacity-50 disabled:pointer-events-none ${VARIANTS[variant]} ${SIZES[size]} ${className}`}
      {...props}
    >
      {children}
    </button>
  );
}

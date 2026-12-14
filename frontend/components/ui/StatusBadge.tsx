type Status =
    | "critical"
    | "high"
    | "medium"
    | "low"
    | "open"
    | "resolved"
    | "active"
    | "online"
    | "offline"
    | "pending";

export default function StatusBadge({
    status,
}: {
    status: Status | string;
}) {
    const styles: Record<string, string> = {
        critical:
            "border-red-400/20 bg-red-400/10 text-red-300",
        high:
            "border-orange-400/20 bg-orange-400/10 text-orange-300",
        medium:
            "border-yellow-400/20 bg-yellow-400/10 text-yellow-300",
        low:
            "border-blue-400/20 bg-blue-400/10 text-blue-300",
        open:
            "border-red-400/20 bg-red-400/10 text-red-300",
        resolved:
            "border-emerald-400/20 bg-emerald-400/10 text-emerald-300",
        active:
            "border-cyan-400/20 bg-cyan-400/10 text-cyan-300",
        online:
            "border-emerald-400/20 bg-emerald-400/10 text-emerald-300",
        offline:
            "border-slate-400/20 bg-slate-400/10 text-slate-400",
        pending:
            "border-yellow-400/20 bg-yellow-400/10 text-yellow-300",
    };

    const style =
        styles[status.toLowerCase()] ??
        "border-slate-400/20 bg-slate-400/10 text-slate-400";

    return (
        <span
            className={`inline-flex items-center rounded-full border px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wide ${style}`}
        >
            {status}
        </span>
    );
}
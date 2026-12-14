import { LucideIcon } from "lucide-react";

export default function StatCard({
    title,
    value,
    description,
    icon: Icon,
    iconClass = "text-cyan-300",
}: {
    title: string;
    value: string | number;
    description?: string;
    icon: LucideIcon;
    iconClass?: string;
}) {
    return (
        <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-5 backdrop-blur-xl transition hover:border-cyan-400/20 hover:bg-white/[0.05]">
            <div className="mb-5 flex items-start justify-between">
                <div>
                    <p className="text-xs text-slate-500">
                        {title}
                    </p>

                    <h3 className="mt-2 text-2xl font-bold text-white">
                        {value}
                    </h3>
                </div>

                <div className="rounded-xl border border-white/10 bg-white/[0.04] p-2.5">
                    <Icon size={20} className={iconClass} />
                </div>
            </div>

            {description && (
                <p className="text-xs text-slate-600">
                    {description}
                </p>
            )}
        </div>
    );
}
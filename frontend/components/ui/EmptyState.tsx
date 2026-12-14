import { Search } from "lucide-react";

export default function EmptyState({
    title,
    description,
}: {
    title: string;
    description?: string;
}) {
    return (
        <div className="rounded-2xl border border-dashed border-white/10 bg-white/[0.02] p-12 text-center">
            <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-white/[0.04]">
                <Search size={21} className="text-slate-600" />
            </div>

            <h3 className="text-sm font-semibold text-slate-300">
                {title}
            </h3>

            {description && (
                <p className="mx-auto mt-2 max-w-md text-xs leading-5 text-slate-600">
                    {description}
                </p>
            )}
        </div>
    );
}
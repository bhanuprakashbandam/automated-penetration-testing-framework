import Link from "next/link";
import { ArrowLeft } from "lucide-react";

export default function PageHeader({
    title,
    description,
    backHref,
    action,
}: {
    title: string;
    description?: string;
    backHref?: string;
    action?: React.ReactNode;
}) {
    return (
        <div className="mb-7 flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
            <div>
                {backHref && (
                    <Link
                        href={backHref}
                        className="mb-3 inline-flex items-center gap-2 text-xs text-slate-500 transition hover:text-cyan-300"
                    >
                        <ArrowLeft size={14} />
                        Back
                    </Link>
                )}

                <h1 className="text-2xl font-bold text-white md:text-3xl">
                    {title}
                </h1>

                {description && (
                    <p className="mt-1 max-w-2xl text-sm text-slate-500">
                        {description}
                    </p>
                )}
            </div>

            {action && <div>{action}</div>}
        </div>
    );
}
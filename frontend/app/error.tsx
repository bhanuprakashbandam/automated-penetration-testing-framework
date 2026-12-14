"use client";

import { useEffect } from "react";
import Link from "next/link";
import {
    AlertTriangle,
    Home,
    RefreshCw,
} from "lucide-react";

export default function ErrorPage({
    error,
    reset,
}: {
    error: Error & { digest?: string };
    reset: () => void;
}) {
    useEffect(() => {
        console.error(error);
    }, [error]);

    return (
        <main className="flex min-h-screen items-center justify-center bg-[#030914] px-6 text-white">
            <div className="max-w-lg text-center">

                <div className="mx-auto mb-6 flex h-16 w-16 items-center justify-center rounded-2xl border border-orange-400/20 bg-orange-400/10">
                    <AlertTriangle
                        size={30}
                        className="text-orange-300"
                    />
                </div>

                <p className="text-xs font-semibold uppercase tracking-[0.25em] text-orange-400">
                    Security Console Error
                </p>

                <h1 className="mt-4 text-3xl font-bold">
                    Something went wrong
                </h1>

                <p className="mt-4 text-sm leading-7 text-slate-500">
                    An unexpected application error occurred while loading
                    this section of SurakshaNetra.
                </p>

                <div className="mt-8 flex flex-col justify-center gap-3 sm:flex-row">
                    <button
                        onClick={() => reset()}
                        className="inline-flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 px-5 py-3 text-sm font-semibold"
                    >
                        <RefreshCw size={16} />
                        Try Again
                    </button>

                    <Link
                        href="/dashboard"
                        className="inline-flex items-center justify-center gap-2 rounded-xl border border-white/10 bg-white/[0.04] px-5 py-3 text-sm text-slate-300"
                    >
                        <Home size={16} />
                        Dashboard
                    </Link>
                </div>
            </div>
        </main>
    );
}
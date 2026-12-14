"use client";

import Link from "next/link";
import { ArrowLeft, Home, Search, ShieldAlert } from "lucide-react";

export default function NotFound() {
    return (
        <main className="relative flex min-h-screen items-center justify-center overflow-hidden bg-[#030914] px-6 text-white">
            <div className="pointer-events-none absolute inset-0">
                <div className="absolute inset-0 bg-[linear-gradient(rgba(34,211,238,0.03)_1px,transparent_1px),linear-gradient(90deg,rgba(34,211,238,0.03)_1px,transparent_1px)] bg-[size:48px_48px]" />

                <div className="absolute left-1/4 top-1/4 h-80 w-80 rounded-full bg-cyan-500/10 blur-[130px]" />

                <div className="absolute right-1/4 bottom-1/4 h-80 w-80 rounded-full bg-purple-500/10 blur-[130px]" />
            </div>

            <div className="relative z-10 max-w-lg text-center">
                <div className="mx-auto mb-7 flex h-20 w-20 items-center justify-center rounded-2xl border border-red-400/20 bg-red-400/10">
                    <ShieldAlert
                        size={38}
                        className="text-red-300"
                    />
                </div>

                <p className="text-sm font-semibold tracking-[0.3em] text-cyan-400">
                    ERROR 404
                </p>

                <h1 className="mt-4 text-4xl font-bold md:text-5xl">
                    Page Not Found
                </h1>

                <p className="mt-5 text-sm leading-7 text-slate-500">
                    The security console could not locate the requested
                    page. The route may have been moved, removed or does
                    not exist yet.
                </p>

                <div className="mt-8 flex flex-col justify-center gap-3 sm:flex-row">
                    <Link
                        href="/dashboard"
                        className="inline-flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 px-5 py-3 text-sm font-semibold"
                    >
                        <Home size={16} />
                        Dashboard
                    </Link>

                    <Link
                        href="/assessments"
                        className="inline-flex items-center justify-center gap-2 rounded-xl border border-white/10 bg-white/[0.04] px-5 py-3 text-sm text-slate-300 hover:border-cyan-400/20"
                    >
                        <Search size={16} />
                        Assessments
                    </Link>
                </div>

                <Link
                    href="/"
                    className="mt-7 inline-flex items-center gap-2 text-xs text-slate-600 hover:text-cyan-300"
                >
                    <ArrowLeft size={13} />
                    Return to home
                </Link>

                <p className="mt-10 text-[10px] text-slate-700">
                    SurakshaNetra Security Engine
                </p>
            </div>
        </main>
    );
}
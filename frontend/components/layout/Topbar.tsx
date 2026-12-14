"use client";

import Link from "next/link";
import {
    Bell,
    ChevronDown,
    Search,
    Shield,
} from "lucide-react";

export default function Topbar() {
    return (
        <header className="fixed left-0 right-0 top-0 z-30 h-20 border-b border-white/10 bg-[#050b16]/80 backdrop-blur-xl lg:left-64">
            <div className="flex h-full items-center justify-between px-4 md:px-6">

                {/* Search */}
                <div className="relative hidden w-full max-w-md md:block">
                    <Search
                        size={18}
                        className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-600"
                    />

                    <input
                        placeholder="Search anything..."
                        className="w-full rounded-xl border border-white/10 bg-white/[0.03] py-2.5 pl-11 pr-4 text-sm text-white outline-none transition placeholder:text-slate-600 focus:border-cyan-400/30"
                    />
                </div>

                {/* Mobile logo */}
                <div className="flex items-center gap-2 md:hidden">
                    <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-cyan-400/10">
                        <Shield size={19} className="text-cyan-300" />
                    </div>

                    <span className="font-semibold">
                        Suraksha<span className="text-cyan-400">Netra</span>
                    </span>
                </div>

                {/* Right */}
                <div className="flex items-center gap-3">

                    {/* Engine */}
                    <div className="hidden items-center gap-2 rounded-lg border border-emerald-400/10 bg-emerald-400/[0.04] px-3 py-2 sm:flex">
                        <span className="h-2 w-2 animate-pulse rounded-full bg-emerald-400" />
                        <span className="text-xs text-emerald-300">
                            Engine Online
                        </span>
                    </div>

                    {/* Notifications */}
                    <Link
                        href="/notifications"
                        className="relative rounded-xl border border-white/10 bg-white/[0.03] p-2.5 text-slate-400 transition hover:border-cyan-400/20 hover:text-cyan-300"
                    >
                        <Bell size={18} />

                        <span className="absolute -right-1 -top-1 flex h-4 min-w-4 items-center justify-center rounded-full bg-cyan-500 px-1 text-[9px] font-bold text-white">
                            3
                        </span>
                    </Link>

                    {/* User */}
                    <Link
                        href="/profile"
                        className="flex items-center gap-3 rounded-xl border border-white/10 bg-white/[0.03] px-2.5 py-1.5 transition hover:border-cyan-400/20"
                    >
                        <div className="flex h-9 w-9 items-center justify-center rounded-full bg-gradient-to-br from-cyan-400 to-blue-600 text-xs font-bold text-white">
                            BP
                        </div>

                        <div className="hidden text-left md:block">
                            <p className="text-xs font-semibold text-white">
                                Bhanu Prakash
                            </p>

                            <p className="text-[10px] text-slate-500">
                                Administrator
                            </p>
                        </div>

                        <ChevronDown
                            size={15}
                            className="hidden text-slate-500 md:block"
                        />
                    </Link>
                </div>
            </div>
        </header>
    );
}
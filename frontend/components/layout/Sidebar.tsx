"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
    Activity,
    Bell,
    BookOpen,
    ClipboardList,
    FileSearch,
    FileText,
    Grid2X2,
    HelpCircle,
    LayoutDashboard,
    Network,
    Search,
    Settings,
    Shield,
    ShieldAlert,
    User,
    Wifi,
    Zap,
} from "lucide-react";

const mainNavigation = [
    {
        label: "Dashboard",
        href: "/dashboard",
        icon: LayoutDashboard,
    },
    {
        label: "New Assessment",
        href: "/assessments/new",
        icon: ClipboardList,
    },
    {
        label: "Assessments",
        href: "/assessments",
        icon: Shield,
    },
    {
        label: "Assets",
        href: "/assets",
        icon: Network,
    },
    {
        label: "Findings",
        href: "/findings",
        icon: FileSearch,
    },
    {
        label: "Evidence",
        href: "/evidence",
        icon: Search,
    },
    {
        label: "Reports",
        href: "/reports",
        icon: FileText,
    },
    {
        label: "Risk & Remediation",
        href: "/risk",
        icon: ShieldAlert,
    },
];

const systemNavigation = [
    {
        label: "Security Modules",
        href: "/modules",
        icon: Wifi,
    },
    {
        label: "Notifications",
        href: "/notifications",
        icon: Bell,
    },
    {
        label: "Help & Documentation",
        href: "/help",
        icon: HelpCircle,
    },
    {
        label: "Settings",
        href: "/settings",
        icon: Settings,
    },
    {
        label: "Profile",
        href: "/profile",
        icon: User,
    },
];

export default function Sidebar() {
    const pathname = usePathname();

    const isActive = (href: string) => {
        if (href === "/dashboard") {
            return pathname === "/dashboard";
        }

        if (href === "/assessments") {
            return (
                pathname === "/assessments" ||
                pathname.startsWith("/assessments/")
            );
        }

        return pathname === href || pathname.startsWith(`${href}/`);
    };

    return (
        <aside className="fixed inset-y-0 left-0 z-50 hidden w-64 border-r border-slate-800/80 bg-[#050a16] lg:block">
            <div className="flex h-full flex-col">
                {/* Logo */}
                <div className="flex h-20 items-center border-b border-slate-800/80 px-5">
                    <Link
                        href="/dashboard"
                        className="flex items-center gap-3"
                    >
                        <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-cyan-400/30 bg-cyan-400/10 shadow-[0_0_20px_rgba(34,211,238,0.08)]">
                            <Shield className="h-5 w-5 text-cyan-400" />
                        </div>

                        <div>
                            <div className="text-[16px] font-bold tracking-tight text-white">
                                Suraksha<span className="text-cyan-400">Netra</span>
                            </div>

                            <div className="mt-0.5 text-[9px] text-slate-500">
                                Security Assessment Platform
                            </div>
                        </div>
                    </Link>
                </div>

                {/* Navigation */}
                <div className="flex-1 overflow-y-auto px-3 py-5">
                    {/* Security Console */}
                    <div className="mb-3 px-3 text-[9px] font-semibold uppercase tracking-[0.2em] text-slate-600">
                        Security Console
                    </div>

                    <nav className="space-y-1">
                        {mainNavigation.map((item) => {
                            const Icon = item.icon;
                            const active = isActive(item.href);

                            return (
                                <Link
                                    key={item.href}
                                    href={item.href}
                                    className={`group relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm transition-all duration-200 ${active
                                            ? "border border-cyan-400/20 bg-cyan-400/[0.08] text-cyan-300 shadow-[0_0_20px_rgba(34,211,238,0.04)]"
                                            : "border border-transparent text-slate-400 hover:bg-slate-900/70 hover:text-slate-200"
                                        }`}
                                >
                                    <Icon
                                        className={`h-[17px] w-[17px] shrink-0 transition-colors ${active
                                                ? "text-cyan-400"
                                                : "text-slate-500 group-hover:text-slate-300"
                                            }`}
                                    />

                                    <span className="truncate">{item.label}</span>

                                    {active && (
                                        <span className="ml-auto h-1.5 w-1.5 rounded-full bg-cyan-400 shadow-[0_0_8px_rgba(34,211,238,0.8)]" />
                                    )}
                                </Link>
                            );
                        })}
                    </nav>

                    {/* System */}
                    <div className="mb-3 mt-7 px-3 text-[9px] font-semibold uppercase tracking-[0.2em] text-slate-600">
                        System
                    </div>

                    <nav className="space-y-1">
                        {systemNavigation.map((item) => {
                            const Icon = item.icon;
                            const active = isActive(item.href);

                            return (
                                <Link
                                    key={item.href}
                                    href={item.href}
                                    className={`group relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm transition-all duration-200 ${active
                                            ? "border border-cyan-400/20 bg-cyan-400/[0.08] text-cyan-300 shadow-[0_0_20px_rgba(34,211,238,0.04)]"
                                            : "border border-transparent text-slate-400 hover:bg-slate-900/70 hover:text-slate-200"
                                        }`}
                                >
                                    <Icon
                                        className={`h-[17px] w-[17px] shrink-0 transition-colors ${active
                                                ? "text-cyan-400"
                                                : "text-slate-500 group-hover:text-slate-300"
                                            }`}
                                    />

                                    <span className="truncate">{item.label}</span>

                                    {active && (
                                        <span className="ml-auto h-1.5 w-1.5 rounded-full bg-cyan-400 shadow-[0_0_8px_rgba(34,211,238,0.8)]" />
                                    )}
                                </Link>
                            );
                        })}
                    </nav>
                </div>

                {/* Engine Status */}
                <div className="border-t border-slate-800/80 p-3">
                    <div className="rounded-xl border border-emerald-400/15 bg-emerald-400/[0.04] p-3">
                        <div className="flex items-center gap-2">
                            <span className="status-pulse h-2 w-2 rounded-full bg-emerald-400" />

                            <span className="text-[11px] font-semibold text-emerald-300">
                                Security Engine Online
                            </span>
                        </div>

                        <div className="mt-1 pl-4 text-[9px] text-slate-500">
                            All systems operational
                        </div>
                    </div>
                </div>
            </div>
        </aside>
    );
}
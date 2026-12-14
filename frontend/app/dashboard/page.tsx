"use client";

import Link from "next/link";
import {
    Activity,
    ArrowRight,
    BarChart3,
    Globe,
    Network,
    Plus,
    ShieldAlert,
    Smartphone,
    Wifi,
} from "lucide-react";

import AppShell from "@/components/layout/AppShell";
import GlassCard from "@/components/ui/GlassCard";
import StatCard from "@/components/ui/StatCard";
import StatusBadge from "@/components/ui/StatusBadge";

const assessments = [
    {
        id: "ASM-C961942D",
        name: "Internal Network Assessment",
        target: "192.168.109.128",
        date: "Today, 09:42",
        findings: 12,
        risk: "critical",
        status: "completed",
    },
    {
        id: "ASM-A721C834",
        name: "Web Application Assessment",
        target: "localhost:3000",
        date: "Yesterday, 16:20",
        findings: 7,
        risk: "high",
        status: "completed",
    },
    {
        id: "ASM-B318F291",
        name: "Wi-Fi Security Assessment",
        target: "Authorized Lab Network",
        date: "Sep 27, 14:10",
        findings: 4,
        risk: "medium",
        status: "completed",
    },
];

const modules = [
    {
        name: "Network",
        icon: Network,
        status: "active",
        progress: 92,
    },
    {
        name: "Web",
        icon: Globe,
        status: "active",
        progress: 78,
    },
    {
        name: "Wi-Fi",
        icon: Wifi,
        status: "active",
        progress: 74,
    },
    {
        name: "Mobile",
        icon: Smartphone,
        status: "beta",
        progress: 55,
    },
];

export default function DashboardPage() {
    return (
        <AppShell>
            <div className="relative overflow-hidden">
                {/* Background */}
                <div className="pointer-events-none absolute inset-0">
                    <div className="absolute left-1/4 top-0 h-72 w-72 rounded-full bg-cyan-500/5 blur-3xl" />
                    <div className="absolute right-0 top-1/3 h-96 w-96 rounded-full bg-purple-500/5 blur-3xl" />
                </div>

                <div className="relative p-4 md:p-6 lg:p-8">

                    {/* Header */}
                    <div className="mb-8 flex flex-col gap-5 md:flex-row md:items-center md:justify-between">
                        <div>
                            <p className="mb-2 text-xs uppercase tracking-[0.2em] text-cyan-400">
                                Security Operations
                            </p>

                            <h1 className="text-2xl font-bold md:text-3xl">
                                Security Dashboard
                            </h1>

                            <p className="mt-2 text-sm text-slate-500">
                                Monitor assessments, assets, findings and security risk.
                            </p>
                        </div>

                        <Link
                            href="/assessments/new"
                            className="inline-flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-cyan-500/10 transition hover:scale-[1.02]"
                        >
                            <Plus size={17} />
                            New Assessment
                        </Link>
                    </div>

                    {/* Stats */}
                    <div className="mb-7 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                        <StatCard
                            title="Total Assessments"
                            value="24"
                            description="+4 this month"
                            icon={Activity}
                            iconClass="text-cyan-300"
                        />

                        <StatCard
                            title="Assets Discovered"
                            value="86"
                            description="72 currently online"
                            icon={Network}
                            iconClass="text-blue-300"
                        />

                        <StatCard
                            title="Critical Findings"
                            value="08"
                            description="3 require immediate action"
                            icon={ShieldAlert}
                            iconClass="text-red-300"
                        />

                        <StatCard
                            title="Overall Risk"
                            value="68"
                            description="Current security score"
                            icon={BarChart3}
                            iconClass="text-orange-300"
                        />
                    </div>

                    {/* Main grid */}
                    <div className="grid gap-6 xl:grid-cols-3">

                        {/* Network Visualization */}
                        <GlassCard className="relative min-h-[430px] overflow-hidden xl:col-span-2">
                            <div className="absolute inset-0 bg-[radial-gradient(circle_at_center,rgba(34,211,238,0.10),transparent_45%)]" />

                            <div className="relative flex items-center justify-between p-5">
                                <div>
                                    <h2 className="font-semibold">
                                        Security Network
                                    </h2>

                                    <p className="mt-1 text-xs text-slate-500">
                                        Live asset visibility
                                    </p>
                                </div>

                                <div className="flex items-center gap-2">
                                    <span className="h-2 w-2 animate-pulse rounded-full bg-emerald-400" />
                                    <span className="text-xs text-emerald-300">
                                        Live
                                    </span>
                                </div>
                            </div>

                            {/* Globe */}
                            <div className="relative flex h-[330px] items-center justify-center">
                                <div className="absolute h-64 w-64 rounded-full border border-cyan-400/20 shadow-[0_0_80px_rgba(34,211,238,0.12)]" />

                                <div className="absolute h-52 w-52 rounded-full border border-blue-400/20" />

                                <div className="absolute h-40 w-40 rounded-full border border-purple-400/20" />

                                <div className="absolute h-28 w-28 rounded-full bg-gradient-to-br from-cyan-400/20 via-blue-500/10 to-purple-500/20 blur-sm" />

                                {/* Center */}
                                <div className="relative z-10 flex h-20 w-20 items-center justify-center rounded-full border border-cyan-400/40 bg-cyan-400/10 shadow-[0_0_40px_rgba(34,211,238,0.25)]">
                                    <Network
                                        size={32}
                                        className="text-cyan-300"
                                    />
                                </div>

                                {/* Nodes */}
                                <Node
                                    className="left-[22%] top-[30%]"
                                    color="bg-emerald-400"
                                />

                                <Node
                                    className="right-[22%] top-[25%]"
                                    color="bg-red-400"
                                />

                                <Node
                                    className="bottom-[22%] left-[30%]"
                                    color="bg-cyan-400"
                                />

                                <Node
                                    className="bottom-[25%] right-[28%]"
                                    color="bg-purple-400"
                                />
                            </div>

                            <div className="absolute bottom-5 left-5 right-5 grid grid-cols-3 gap-3">
                                <MiniMetric
                                    label="Hosts"
                                    value="18"
                                />

                                <MiniMetric
                                    label="Services"
                                    value="47"
                                />

                                <MiniMetric
                                    label="Alerts"
                                    value="12"
                                />
                            </div>
                        </GlassCard>

                        {/* Risk */}
                        <GlassCard className="p-5">
                            <div className="mb-7 flex items-center justify-between">
                                <div>
                                    <h2 className="font-semibold">
                                        Risk Overview
                                    </h2>

                                    <p className="mt-1 text-xs text-slate-500">
                                        Current security posture
                                    </p>
                                </div>

                                <BarChart3
                                    size={19}
                                    className="text-orange-300"
                                />
                            </div>

                            <div className="flex justify-center">
                                <div className="relative flex h-48 w-48 items-center justify-center rounded-full border-[14px] border-orange-400/20">
                                    <div className="absolute inset-[-14px] rounded-full border-[14px] border-transparent border-t-orange-400 border-r-orange-400 rotate-[-35deg]" />

                                    <div className="text-center">
                                        <p className="text-4xl font-bold">
                                            68
                                        </p>

                                        <p className="text-xs text-slate-500">
                                            Risk Score
                                        </p>
                                    </div>
                                </div>
                            </div>

                            <div className="mt-7 space-y-4">
                                <RiskRow
                                    label="Critical"
                                    value="3"
                                    width="18%"
                                    className="bg-red-400"
                                />

                                <RiskRow
                                    label="High"
                                    value="5"
                                    width="32%"
                                    className="bg-orange-400"
                                />

                                <RiskRow
                                    label="Medium"
                                    value="9"
                                    width="55%"
                                    className="bg-yellow-400"
                                />

                                <RiskRow
                                    label="Low"
                                    value="14"
                                    width="75%"
                                    className="bg-cyan-400"
                                />
                            </div>
                        </GlassCard>
                    </div>

                    {/* Modules */}
                    <section className="mt-7">
                        <div className="mb-4 flex items-end justify-between">
                            <div>
                                <h2 className="font-semibold">
                                    Security Modules
                                </h2>

                                <p className="mt-1 text-xs text-slate-500">
                                    Assessment engine readiness
                                </p>
                            </div>

                            <Link
                                href="/modules"
                                className="text-xs text-cyan-400 hover:text-cyan-300"
                            >
                                View all →
                            </Link>
                        </div>

                        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                            {modules.map((module) => {
                                const Icon = module.icon;

                                return (
                                    <GlassCard
                                        key={module.name}
                                        className="p-5 transition hover:-translate-y-0.5 hover:border-cyan-400/20"
                                    >
                                        <div className="mb-5 flex items-center justify-between">
                                            <div className="rounded-xl bg-cyan-400/10 p-3">
                                                <Icon
                                                    size={21}
                                                    className="text-cyan-300"
                                                />
                                            </div>

                                            <StatusBadge
                                                status={
                                                    module.status === "active"
                                                        ? "active"
                                                        : "pending"
                                                }
                                            />
                                        </div>

                                        <h3 className="font-semibold">
                                            {module.name}
                                        </h3>

                                        <div className="mt-4">
                                            <div className="mb-2 flex justify-between text-[10px] text-slate-500">
                                                <span>Readiness</span>
                                                <span>{module.progress}%</span>
                                            </div>

                                            <div className="h-1.5 overflow-hidden rounded-full bg-white/5">
                                                <div
                                                    className="h-full rounded-full bg-gradient-to-r from-cyan-400 to-blue-500"
                                                    style={{
                                                        width: `${module.progress}%`,
                                                    }}
                                                />
                                            </div>
                                        </div>
                                    </GlassCard>
                                );
                            })}
                        </div>
                    </section>

                    {/* Recent assessments */}
                    <section className="mt-7">
                        <div className="mb-4 flex items-end justify-between">
                            <div>
                                <h2 className="font-semibold">
                                    Recent Assessments
                                </h2>

                                <p className="mt-1 text-xs text-slate-500">
                                    Latest security assessment activity
                                </p>
                            </div>

                            <Link
                                href="/history"
                                className="text-xs text-cyan-400 hover:text-cyan-300"
                            >
                                View history →
                            </Link>
                        </div>

                        <GlassCard className="overflow-hidden">
                            <div className="hidden overflow-x-auto md:block">
                                <table className="w-full text-left">
                                    <thead>
                                        <tr className="border-b border-white/10 text-[10px] uppercase tracking-wider text-slate-600">
                                            <th className="px-5 py-4">
                                                Assessment
                                            </th>

                                            <th className="px-5 py-4">
                                                Target
                                            </th>

                                            <th className="px-5 py-4">
                                                Findings
                                            </th>

                                            <th className="px-5 py-4">
                                                Risk
                                            </th>

                                            <th className="px-5 py-4">
                                                Status
                                            </th>

                                            <th className="px-5 py-4" />
                                        </tr>
                                    </thead>

                                    <tbody>
                                        {assessments.map((assessment) => (
                                            <tr
                                                key={assessment.id}
                                                className="border-b border-white/5 last:border-0 hover:bg-white/[0.02]"
                                            >
                                                <td className="px-5 py-4">
                                                    <p className="text-sm font-medium">
                                                        {assessment.name}
                                                    </p>

                                                    <p className="mt-1 text-[10px] text-slate-600">
                                                        {assessment.id}
                                                    </p>
                                                </td>

                                                <td className="px-5 py-4 text-xs text-slate-400">
                                                    {assessment.target}
                                                </td>

                                                <td className="px-5 py-4 text-xs text-slate-400">
                                                    {assessment.findings}
                                                </td>

                                                <td className="px-5 py-4">
                                                    <StatusBadge status={assessment.risk} />
                                                </td>

                                                <td className="px-5 py-4">
                                                    <StatusBadge status="resolved" />
                                                </td>

                                                <td className="px-5 py-4">
                                                    <button className="text-slate-600 hover:text-cyan-300">
                                                        <ArrowRight size={16} />
                                                    </button>
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>

                            {/* Mobile */}
                            <div className="space-y-3 p-4 md:hidden">
                                {assessments.map((assessment) => (
                                    <div
                                        key={assessment.id}
                                        className="rounded-xl border border-white/10 bg-white/[0.02] p-4"
                                    >
                                        <div className="flex items-start justify-between gap-3">
                                            <div>
                                                <p className="text-sm font-semibold">
                                                    {assessment.name}
                                                </p>

                                                <p className="mt-1 text-[10px] text-slate-600">
                                                    {assessment.target}
                                                </p>
                                            </div>

                                            <StatusBadge status={assessment.risk} />
                                        </div>

                                        <div className="mt-4 flex items-center justify-between">
                                            <span className="text-xs text-slate-500">
                                                {assessment.findings} findings
                                            </span>

                                            <span className="text-[10px] text-slate-600">
                                                {assessment.date}
                                            </span>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </GlassCard>
                    </section>

                </div>
            </div>
        </AppShell>
    );
}

function Node({
    className,
    color,
}: {
    className: string;
    color: string;
}) {
    return (
        <div className={`absolute ${className}`}>
            <span
                className={`block h-3 w-3 rounded-full ${color} shadow-[0_0_15px_currentColor]`}
            />
        </div>
    );
}

function MiniMetric({
    label,
    value,
}: {
    label: string;
    value: string;
}) {
    return (
        <div className="rounded-xl border border-white/10 bg-black/20 p-3">
            <p className="text-[10px] text-slate-600">
                {label}
            </p>

            <p className="mt-1 text-sm font-semibold">
                {value}
            </p>
        </div>
    );
}

function RiskRow({
    label,
    value,
    width,
    className,
}: {
    label: string;
    value: string;
    width: string;
    className: string;
}) {
    return (
        <div>
            <div className="mb-1 flex justify-between text-[10px]">
                <span className="text-slate-500">
                    {label}
                </span>

                <span className="text-slate-400">
                    {value}
                </span>
            </div>

            <div className="h-1.5 rounded-full bg-white/5">
                <div
                    className={`h-full rounded-full ${className}`}
                    style={{ width }}
                />
            </div>
        </div>
    );
}
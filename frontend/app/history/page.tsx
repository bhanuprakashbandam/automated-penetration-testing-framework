"use client";

import {
    ArrowRight,
    CalendarDays,
    CheckCircle2,
    Clock3,
    FileText,
    History as HistoryIcon,
    Search,
    ShieldAlert,
    Target,
} from "lucide-react";
import { useState } from "react";
import AppShell from "@/components/layout/AppShell";
import GlassCard from "@/components/ui/GlassCard";
import PageHeader from "@/components/ui/PageHeader";
import StatCard from "@/components/ui/StatCard";
import StatusBadge from "@/components/ui/StatusBadge";

const assessments = [
    {
        id: "ASM-C961942D",
        name: "Metasploitable Network Assessment",
        target: "192.168.109.128",
        date: "2026-09-30",
        time: "10:41 AM",
        duration: "14m 18s",
        assets: 12,
        findings: 12,
        risk: 68,
        status: "completed" as const,
    },
    {
        id: "ASM-A8421BC7",
        name: "Ubuntu Host Security Assessment",
        target: "192.168.109.129",
        date: "2026-09-28",
        time: "03:22 PM",
        duration: "8m 42s",
        assets: 8,
        findings: 6,
        risk: 42,
        status: "completed" as const,
    },
    {
        id: "ASM-F7192D11",
        name: "Web Application Assessment",
        target: "192.168.109.130",
        date: "2026-09-26",
        time: "11:15 AM",
        duration: "21m 05s",
        assets: 5,
        findings: 9,
        risk: 57,
        status: "completed" as const,
    },
    {
        id: "ASM-E3814A92",
        name: "Internal Network Discovery",
        target: "192.168.109.0/24",
        date: "2026-09-24",
        time: "09:35 AM",
        duration: "6m 31s",
        assets: 24,
        findings: 4,
        risk: 24,
        status: "completed" as const,
    },
    {
        id: "ASM-B2947C18",
        name: "Security Baseline Assessment",
        target: "192.168.109.1",
        date: "2026-09-20",
        time: "04:10 PM",
        duration: "4m 12s",
        assets: 1,
        findings: 2,
        risk: 18,
        status: "completed" as const,
    },
];

export default function HistoryPage() {
    const [search, setSearch] = useState("");
    const [statusFilter, setStatusFilter] = useState("all");

    const filteredAssessments = assessments.filter((assessment) => {
        const query = search.toLowerCase();

        const matchesSearch =
            assessment.id.toLowerCase().includes(query) ||
            assessment.name.toLowerCase().includes(query) ||
            assessment.target.toLowerCase().includes(query);

        const matchesStatus =
            statusFilter === "all" ||
            assessment.status === statusFilter;

        return matchesSearch && matchesStatus;
    });

    const completedCount = assessments.filter(
        (item) => item.status === "completed"
    ).length;

    const totalFindings = assessments.reduce(
        (sum, item) => sum + item.findings,
        0
    );

    const averageRisk = Math.round(
        assessments.reduce((sum, item) => sum + item.risk, 0) /
        assessments.length
    );

    return (
        <AppShell>
            <div className="page-enter min-h-screen px-4 py-6 sm:px-6 lg:px-8">
                <PageHeader
                    title="Assessment History"
                    description="Review previous security assessments, findings, and risk trends."
                    icon={HistoryIcon}
                />

                {/* Summary */}
                <div className="mt-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                    <StatCard
                        title="Total Assessments"
                        value={assessments.length}
                        icon={HistoryIcon}
                        description="Recorded assessments"
                    />

                    <StatCard
                        title="Completed"
                        value={completedCount}
                        icon={CheckCircle2}
                        description="Successfully completed"
                    />

                    <StatCard
                        title="Total Findings"
                        value={totalFindings}
                        icon={ShieldAlert}
                        description="Across all assessments"
                    />

                    <StatCard
                        title="Average Risk"
                        value={averageRisk}
                        icon={Target}
                        description="Contextual risk score"
                    />
                </div>

                {/* Search / Filters */}
                <GlassCard className="mt-6">
                    <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
                        <div className="relative w-full lg:max-w-md">
                            <Search
                                size={18}
                                className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500"
                            />

                            <input
                                value={search}
                                onChange={(e) => setSearch(e.target.value)}
                                placeholder="Search assessments..."
                                className="cyber-input pl-10"
                            />
                        </div>

                        <div className="flex flex-wrap gap-2">
                            {["all", "completed"].map((status) => (
                                <button
                                    key={status}
                                    onClick={() => setStatusFilter(status)}
                                    className={`rounded-lg border px-4 py-2 text-xs font-medium transition ${statusFilter === status
                                            ? "border-cyan-400/30 bg-cyan-400/10 text-cyan-300"
                                            : "border-white/10 bg-white/5 text-slate-400 hover:text-white"
                                        }`}
                                >
                                    {status === "all" ? "All" : "Completed"}
                                </button>
                            ))}
                        </div>
                    </div>
                </GlassCard>

                {/* Desktop Table */}
                <GlassCard className="mt-6 hidden overflow-hidden p-0 lg:block">
                    <div className="border-b border-white/10 px-5 py-4">
                        <div className="flex items-center justify-between">
                            <div>
                                <h2 className="font-semibold text-white">
                                    Previous Assessments
                                </h2>

                                <p className="mt-1 text-xs text-slate-500">
                                    Assessment execution history
                                </p>
                            </div>

                            <span className="rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-xs text-slate-400">
                                {filteredAssessments.length} results
                            </span>
                        </div>
                    </div>

                    <div className="overflow-x-auto">
                        <table className="w-full">
                            <thead>
                                <tr className="border-b border-white/10 text-left text-xs text-slate-500">
                                    <th className="px-5 py-4 font-medium">
                                        Assessment
                                    </th>
                                    <th className="px-5 py-4 font-medium">
                                        Target
                                    </th>
                                    <th className="px-5 py-4 font-medium">
                                        Date
                                    </th>
                                    <th className="px-5 py-4 font-medium">
                                        Duration
                                    </th>
                                    <th className="px-5 py-4 font-medium">
                                        Findings
                                    </th>
                                    <th className="px-5 py-4 font-medium">
                                        Risk
                                    </th>
                                    <th className="px-5 py-4 font-medium">
                                        Status
                                    </th>
                                    <th className="px-5 py-4 font-medium">
                                        Action
                                    </th>
                                </tr>
                            </thead>

                            <tbody>
                                {filteredAssessments.map((assessment) => (
                                    <tr
                                        key={assessment.id}
                                        className="border-b border-white/5 transition hover:bg-white/[0.025]"
                                    >
                                        <td className="px-5 py-4">
                                            <div>
                                                <p className="text-sm font-semibold text-white">
                                                    {assessment.name}
                                                </p>

                                                <p className="mt-1 font-mono text-[11px] text-cyan-400">
                                                    {assessment.id}
                                                </p>
                                            </div>
                                        </td>

                                        <td className="px-5 py-4">
                                            <span className="font-mono text-xs text-slate-400">
                                                {assessment.target}
                                            </span>
                                        </td>

                                        <td className="px-5 py-4">
                                            <div className="flex items-center gap-2">
                                                <CalendarDays
                                                    size={14}
                                                    className="text-slate-500"
                                                />

                                                <div>
                                                    <p className="text-xs text-white">
                                                        {assessment.date}
                                                    </p>

                                                    <p className="mt-1 text-[11px] text-slate-600">
                                                        {assessment.time}
                                                    </p>
                                                </div>
                                            </div>
                                        </td>

                                        <td className="px-5 py-4">
                                            <div className="flex items-center gap-2 text-xs text-slate-400">
                                                <Clock3 size={14} />
                                                {assessment.duration}
                                            </div>
                                        </td>

                                        <td className="px-5 py-4">
                                            <span className="text-sm font-semibold text-white">
                                                {assessment.findings}
                                            </span>
                                        </td>

                                        <td className="px-5 py-4">
                                            <span
                                                className={`font-semibold ${assessment.risk >= 70
                                                        ? "text-red-400"
                                                        : assessment.risk >= 50
                                                            ? "text-orange-400"
                                                            : assessment.risk >= 30
                                                                ? "text-yellow-400"
                                                                : "text-emerald-400"
                                                    }`}
                                            >
                                                {assessment.risk}
                                            </span>
                                        </td>

                                        <td className="px-5 py-4">
                                            <StatusBadge status="resolved" />
                                        </td>

                                        <td className="px-5 py-4">
                                            <button
                                                onClick={() =>
                                                (window.location.href =
                                                    "/assessments/results")
                                                }
                                                className="flex items-center gap-1.5 text-xs text-cyan-400 transition hover:text-cyan-300"
                                            >
                                                View
                                                <ArrowRight size={14} />
                                            </button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>

                    {filteredAssessments.length === 0 && (
                        <div className="p-12 text-center text-sm text-slate-500">
                            No assessments found.
                        </div>
                    )}
                </GlassCard>

                {/* Mobile Cards */}
                <div className="mt-6 space-y-4 lg:hidden">
                    {filteredAssessments.map((assessment) => (
                        <GlassCard key={assessment.id}>
                            <div className="flex items-start justify-between gap-4">
                                <div>
                                    <p className="text-sm font-semibold text-white">
                                        {assessment.name}
                                    </p>

                                    <p className="mt-1 font-mono text-xs text-cyan-400">
                                        {assessment.id}
                                    </p>
                                </div>

                                <StatusBadge status="resolved" />
                            </div>

                            <div className="mt-5 grid grid-cols-2 gap-3">
                                <div className="rounded-lg border border-white/10 bg-white/[0.025] p-3">
                                    <p className="text-[11px] text-slate-500">
                                        Target
                                    </p>

                                    <p className="mt-1 break-all font-mono text-xs text-white">
                                        {assessment.target}
                                    </p>
                                </div>

                                <div className="rounded-lg border border-white/10 bg-white/[0.025] p-3">
                                    <p className="text-[11px] text-slate-500">
                                        Date
                                    </p>

                                    <p className="mt-1 text-xs text-white">
                                        {assessment.date}
                                    </p>
                                </div>

                                <div className="rounded-lg border border-white/10 bg-white/[0.025] p-3">
                                    <p className="text-[11px] text-slate-500">
                                        Findings
                                    </p>

                                    <p className="mt-1 text-sm font-semibold text-white">
                                        {assessment.findings}
                                    </p>
                                </div>

                                <div className="rounded-lg border border-white/10 bg-white/[0.025] p-3">
                                    <p className="text-[11px] text-slate-500">
                                        Risk
                                    </p>

                                    <p className="mt-1 text-sm font-semibold text-orange-400">
                                        {assessment.risk}
                                    </p>
                                </div>
                            </div>

                            <div className="mt-4 flex items-center justify-between border-t border-white/10 pt-4">
                                <div className="flex items-center gap-2 text-xs text-slate-500">
                                    <Clock3 size={14} />
                                    {assessment.duration}
                                </div>

                                <button
                                    onClick={() =>
                                    (window.location.href =
                                        "/assessments/results")
                                    }
                                    className="flex items-center gap-1.5 text-xs text-cyan-400"
                                >
                                    View Report
                                    <ArrowRight size={14} />
                                </button>
                            </div>
                        </GlassCard>
                    ))}

                    {filteredAssessments.length === 0 && (
                        <div className="rounded-xl border border-white/10 bg-white/[0.02] p-10 text-center text-sm text-slate-500">
                            No assessments found.
                        </div>
                    )}
                </div>

                {/* Timeline */}
                <GlassCard className="mt-6">
                    <div className="flex items-center gap-2">
                        <HistoryIcon
                            size={18}
                            className="text-cyan-400"
                        />

                        <h2 className="font-semibold text-white">
                            Assessment Timeline
                        </h2>
                    </div>

                    <div className="mt-6 space-y-5">
                        {assessments.slice(0, 4).map((assessment, index) => (
                            <div
                                key={assessment.id}
                                className="relative flex gap-4"
                            >
                                <div className="relative flex flex-col items-center">
                                    <div className="flex h-9 w-9 items-center justify-center rounded-full border border-cyan-400/20 bg-cyan-400/10">
                                        <CheckCircle2
                                            size={17}
                                            className="text-cyan-400"
                                        />
                                    </div>

                                    {index < 3 && (
                                        <div className="absolute top-10 h-full w-px bg-white/10" />
                                    )}
                                </div>

                                <div className="pb-3">
                                    <p className="text-sm font-semibold text-white">
                                        {assessment.name}
                                    </p>

                                    <p className="mt-1 text-xs text-slate-500">
                                        {assessment.date} • {assessment.time} •{" "}
                                        {assessment.findings} findings
                                    </p>
                                </div>
                            </div>
                        ))}
                    </div>
                </GlassCard>

                <div className="mt-6 rounded-xl border border-cyan-400/10 bg-cyan-400/[0.03] p-4">
                    <p className="text-xs leading-6 text-slate-400">
                        Assessment history is currently populated with
                        demonstration data. The final version will load previous
                        assessments directly from the SurakshaNetra FastAPI
                        backend and SQLite persistence layer.
                    </p>
                </div>
            </div>
        </AppShell>
    );
}
"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import {
    Activity,
    ArrowRight,
    Calendar,
    CheckCircle2,
    ClipboardList,
    Clock3,
    Plus,
    Search,
    ShieldAlert,
    Target,
} from "lucide-react";

import AppShell from "@/components/layout/AppShell";
import GlassCard from "@/components/ui/GlassCard";
import StatCard from "@/components/ui/StatCard";
import StatusBadge from "@/components/ui/StatusBadge";

type Assessment = {
    id: string;
    name: string;
    target: string;
    modules: string[];
    status: "completed" | "running" | "pending";
    findings: number;
    risk: "critical" | "high" | "medium" | "low";
    date: string;
    duration: string;
};

const assessments: Assessment[] = [
    {
        id: "ASM-C961942D",
        name: "Internal Network Assessment",
        target: "192.168.109.128",
        modules: ["Network", "Vulnerability"],
        status: "completed",
        findings: 12,
        risk: "critical",
        date: "Today, 09:42",
        duration: "18m 43s",
    },
    {
        id: "ASM-A721C834",
        name: "Web Application Assessment",
        target: "localhost:3000",
        modules: ["Web", "Vulnerability"],
        status: "completed",
        findings: 7,
        risk: "high",
        date: "Yesterday, 16:20",
        duration: "12m 08s",
    },
    {
        id: "ASM-B318F291",
        name: "Wi-Fi Security Assessment",
        target: "Authorized Lab Network",
        modules: ["Wi-Fi"],
        status: "completed",
        findings: 4,
        risk: "medium",
        date: "Sep 27, 14:10",
        duration: "08m 31s",
    },
    {
        id: "ASM-D492E117",
        name: "Mobile Security Assessment",
        target: "Android Test Device",
        modules: ["Mobile"],
        status: "running",
        findings: 2,
        risk: "medium",
        date: "Today, 10:04",
        duration: "03m 27s",
    },
    {
        id: "ASM-E813A420",
        name: "Ubuntu Lab Assessment",
        target: "192.168.109.129",
        modules: ["Network", "Host"],
        status: "pending",
        findings: 0,
        risk: "low",
        date: "Sep 25, 11:30",
        duration: "--",
    },
];

const statusFilters = [
    "All",
    "Completed",
    "Running",
    "Pending",
];

export default function AssessmentsPage() {
    const [search, setSearch] = useState("");
    const [status, setStatus] = useState("All");

    const filteredAssessments = useMemo(() => {
        return assessments.filter((assessment) => {
            const query = search.toLowerCase();

            const matchesSearch =
                assessment.name.toLowerCase().includes(query) ||
                assessment.id.toLowerCase().includes(query) ||
                assessment.target.toLowerCase().includes(query);

            const matchesStatus =
                status === "All" ||
                assessment.status.toLowerCase() ===
                status.toLowerCase();

            return matchesSearch && matchesStatus;
        });
    }, [search, status]);

    return (
        <AppShell>
            <div className="relative min-h-screen overflow-hidden">
                <div className="pointer-events-none absolute inset-0">
                    <div className="absolute left-1/4 top-0 h-80 w-80 rounded-full bg-cyan-500/5 blur-3xl" />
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
                                Assessments
                            </h1>

                            <p className="mt-2 max-w-2xl text-sm text-slate-500">
                                Manage authorized security assessments and
                                review their execution history.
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
                            description="All security assessments"
                            icon={ClipboardList}
                            iconClass="text-cyan-300"
                        />

                        <StatCard
                            title="Completed"
                            value="21"
                            description="Successfully completed"
                            icon={CheckCircle2}
                            iconClass="text-emerald-300"
                        />

                        <StatCard
                            title="Running"
                            value="01"
                            description="Currently executing"
                            icon={Activity}
                            iconClass="text-blue-300"
                        />

                        <StatCard
                            title="Total Findings"
                            value="42"
                            description="Across all assessments"
                            icon={ShieldAlert}
                            iconClass="text-red-300"
                        />
                    </div>

                    {/* Search / Filters */}
                    <GlassCard className="mb-6 p-4">
                        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">

                            <div className="relative w-full lg:max-w-md">
                                <Search
                                    size={17}
                                    className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-600"
                                />

                                <input
                                    value={search}
                                    onChange={(e) =>
                                        setSearch(e.target.value)
                                    }
                                    placeholder="Search assessment, ID or target..."
                                    className="w-full rounded-xl border border-white/10 bg-black/20 py-3 pl-11 pr-4 text-sm text-white outline-none transition placeholder:text-slate-600 focus:border-cyan-400/30"
                                />
                            </div>

                            <div className="flex flex-wrap gap-2">
                                {statusFilters.map((item) => (
                                    <button
                                        key={item}
                                        onClick={() => setStatus(item)}
                                        className={`rounded-lg border px-3 py-2 text-xs transition ${status === item
                                            ? "border-cyan-400/30 bg-cyan-400/10 text-cyan-300"
                                            : "border-white/10 bg-white/[0.02] text-slate-500 hover:text-white"
                                            }`}
                                    >
                                        {item}
                                    </button>
                                ))}
                            </div>
                        </div>
                    </GlassCard>

                    {/* Registry */}
                    <GlassCard className="overflow-hidden">

                        <div className="flex items-center justify-between border-b border-white/10 px-5 py-4">
                            <div>
                                <h2 className="font-semibold">
                                    Assessment Registry
                                </h2>

                                <p className="mt-1 text-xs text-slate-600">
                                    {filteredAssessments.length} assessments displayed
                                </p>
                            </div>

                            <div className="hidden items-center gap-2 text-xs text-slate-500 sm:flex">
                                <Clock3 size={14} />
                                Latest activity
                            </div>
                        </div>

                        {/* Desktop */}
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
                                            Modules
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

                                        <th className="px-5 py-4">
                                            Date
                                        </th>

                                        <th className="px-5 py-4" />
                                    </tr>
                                </thead>

                                <tbody>
                                    {filteredAssessments.map((assessment) => (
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

                                            <td className="px-5 py-4">
                                                <div className="flex items-center gap-2">
                                                    <Target
                                                        size={14}
                                                        className="text-cyan-400"
                                                    />

                                                    <span className="text-xs text-slate-400">
                                                        {assessment.target}
                                                    </span>
                                                </div>
                                            </td>

                                            <td className="px-5 py-4">
                                                <div className="flex flex-wrap gap-1">
                                                    {assessment.modules.map((item) => (
                                                        <span
                                                            key={item}
                                                            className="rounded-md border border-white/10 bg-white/[0.03] px-2 py-1 text-[9px] text-slate-400"
                                                        >
                                                            {item}
                                                        </span>
                                                    ))}
                                                </div>
                                            </td>

                                            <td className="px-5 py-4">
                                                <span className="text-sm font-semibold text-slate-300">
                                                    {assessment.findings}
                                                </span>
                                            </td>

                                            <td className="px-5 py-4">
                                                <StatusBadge
                                                    status={assessment.risk}
                                                />
                                            </td>

                                            <td className="px-5 py-4">
                                                <StatusBadge
                                                    status={assessment.status}
                                                />
                                            </td>

                                            <td className="px-5 py-4">
                                                <div className="flex items-center gap-2 text-xs text-slate-500">
                                                    <Calendar size={13} />
                                                    {assessment.date}
                                                </div>
                                            </td>

                                            <td className="px-5 py-4">
                                                {assessment.status === "running" ? (
                                                    <Link
                                                        href="/assessments/live"
                                                        className="text-xs text-cyan-400 hover:text-cyan-300"
                                                    >
                                                        Monitor
                                                    </Link>
                                                ) : (
                                                    <Link
                                                        href="/assessments/results"
                                                        className="inline-flex items-center gap-1 text-xs text-slate-500 hover:text-cyan-300"
                                                    >
                                                        View
                                                        <ArrowRight size={13} />
                                                    </Link>
                                                )}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>

                            </table>
                        </div>

                        {/* Mobile */}
                        <div className="space-y-3 p-4 md:hidden">
                            {filteredAssessments.map((assessment) => (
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
                                                {assessment.id}
                                            </p>
                                        </div>

                                        <StatusBadge
                                            status={assessment.status}
                                        />
                                    </div>

                                    <div className="mt-4 space-y-3">

                                        <div className="flex items-center gap-2 text-xs text-slate-400">
                                            <Target
                                                size={14}
                                                className="text-cyan-400"
                                            />
                                            {assessment.target}
                                        </div>

                                        <div className="flex flex-wrap gap-1">
                                            {assessment.modules.map((item) => (
                                                <span
                                                    key={item}
                                                    className="rounded-md border border-white/10 px-2 py-1 text-[9px] text-slate-500"
                                                >
                                                    {item}
                                                </span>
                                            ))}
                                        </div>

                                        <div className="grid grid-cols-2 gap-3">
                                            <Info
                                                label="Findings"
                                                value={String(assessment.findings)}
                                            />

                                            <Info
                                                label="Risk"
                                                value={assessment.risk}
                                            />

                                            <Info
                                                label="Duration"
                                                value={assessment.duration}
                                            />

                                            <Info
                                                label="Date"
                                                value={assessment.date}
                                            />
                                        </div>

                                        {assessment.status === "running" ? (
                                            <Link
                                                href="/assessments/live"
                                                className="flex items-center justify-center gap-2 rounded-lg bg-cyan-400/10 py-2.5 text-xs text-cyan-300"
                                            >
                                                Monitor Assessment
                                                <ArrowRight size={14} />
                                            </Link>
                                        ) : (
                                            <Link
                                                href="/assessments/results"
                                                className="flex items-center justify-center gap-2 rounded-lg bg-white/[0.04] py-2.5 text-xs text-slate-400"
                                            >
                                                View Results
                                                <ArrowRight size={14} />
                                            </Link>
                                        )}
                                    </div>
                                </div>
                            ))}
                        </div>

                        {filteredAssessments.length === 0 && (
                            <div className="p-14 text-center">
                                <Search
                                    size={30}
                                    className="mx-auto mb-3 text-slate-700"
                                />

                                <p className="text-sm text-slate-400">
                                    No assessments found
                                </p>

                                <p className="mt-1 text-xs text-slate-600">
                                    Try changing your search or status filter.
                                </p>
                            </div>
                        )}
                    </GlassCard>

                    {/* Workflow */}
                    <div className="mt-6 rounded-2xl border border-cyan-400/10 bg-cyan-400/[0.02] p-5">
                        <p className="mb-4 text-[10px] uppercase tracking-widest text-cyan-400">
                            Assessment Workflow
                        </p>

                        <div className="flex flex-wrap items-center gap-3 text-xs">
                            <Step label="Define Scope" />
                            <Arrow />
                            <Step label="Select Modules" />
                            <Arrow />
                            <Step label="Run Assessment" />
                            <Arrow />
                            <Step label="Analyze Results" />
                            <Arrow />
                            <Step label="Generate Report" />
                        </div>
                    </div>

                </div>
            </div>
        </AppShell>
    );
}

function Info({
    label,
    value,
}: {
    label: string;
    value: string;
}) {
    return (
        <div className="rounded-lg border border-white/5 bg-white/[0.02] p-3">
            <p className="text-[10px] text-slate-600">
                {label}
            </p>

            <p className="mt-1 truncate text-xs capitalize text-slate-300">
                {value}
            </p>
        </div>
    );
}

function Step({ label }: { label: string }) {
    return (
        <div className="rounded-lg border border-white/10 bg-white/[0.03] px-3 py-2 text-slate-400">
            {label}
        </div>
    );
}

function Arrow() {
    return (
        <span className="text-slate-700">
            →
        </span>
    );
}
"use client";

import {
    AlertTriangle,
    CheckCircle2,
    Clipboard,
    Copy,
    Database,
    FileSearch,
    Search,
    ShieldCheck,
    Terminal,
} from "lucide-react";
import { useState } from "react";
import AppShell from "@/components/layout/AppShell";
import GlassCard from "@/components/ui/GlassCard";
import PageHeader from "@/components/ui/PageHeader";
import StatusBadge from "@/components/ui/StatusBadge";

const evidenceData = [
    {
        id: "EV-001",
        finding: "FND-001",
        title: "Exposed SSH Service",
        target: "192.168.109.128",
        module: "Network",
        method: "Nmap Service Detection",
        timestamp: "2026-09-30 10:42:18",
        severity: "critical" as const,
        output:
            "22/tcp open ssh OpenSSH 7.2p2 Ubuntu 4ubuntu2.10",
    },
    {
        id: "EV-002",
        finding: "FND-002",
        title: "HTTP Service Detected",
        target: "192.168.109.128",
        module: "Network",
        method: "Port & Service Enumeration",
        timestamp: "2026-09-30 10:42:24",
        severity: "high" as const,
        output:
            "80/tcp open http Apache httpd 2.4.18",
    },
    {
        id: "EV-003",
        finding: "FND-003",
        title: "Web Security Header Missing",
        target: "192.168.109.128",
        module: "Web",
        method: "HTTP Header Analysis",
        timestamp: "2026-09-30 10:43:11",
        severity: "medium" as const,
        output:
            "Missing header: Content-Security-Policy",
    },
    {
        id: "EV-004",
        finding: "FND-004",
        title: "TLS Configuration Observation",
        target: "192.168.109.130",
        module: "Web",
        method: "TLS Configuration Analysis",
        timestamp: "2026-09-30 10:44:03",
        severity: "low" as const,
        output:
            "TLS service detected. Configuration requires review.",
    },
];

export default function EvidencePage() {
    const [search, setSearch] = useState("");
    const [selectedId, setSelectedId] = useState("EV-001");
    const [copied, setCopied] = useState(false);

    const filteredEvidence = evidenceData.filter((item) => {
        const value = search.toLowerCase();

        return (
            item.id.toLowerCase().includes(value) ||
            item.finding.toLowerCase().includes(value) ||
            item.title.toLowerCase().includes(value) ||
            item.target.toLowerCase().includes(value) ||
            item.module.toLowerCase().includes(value)
        );
    });

    const selectedEvidence =
        evidenceData.find((item) => item.id === selectedId) ??
        evidenceData[0];

    const copyOutput = async () => {
        await navigator.clipboard.writeText(selectedEvidence.output);
        setCopied(true);

        setTimeout(() => {
            setCopied(false);
        }, 1500);
    };

    return (
        <AppShell>
            <div className="page-enter min-h-screen px-4 py-6 sm:px-6 lg:px-8">
                <PageHeader
                    title="Evidence Registry"
                    description="Review the technical evidence collected during security assessments."
                    icon={FileSearch}
                />

                <div className="mt-6 grid gap-6 xl:grid-cols-[420px_1fr]">
                    {/* Evidence List */}
                    <GlassCard className="overflow-hidden p-0">
                        <div className="border-b border-white/10 p-4">
                            <div className="relative">
                                <Search
                                    size={18}
                                    className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500"
                                />

                                <input
                                    value={search}
                                    onChange={(e) => setSearch(e.target.value)}
                                    placeholder="Search evidence..."
                                    className="cyber-input pl-10"
                                />
                            </div>
                        </div>

                        <div className="max-h-[650px] overflow-y-auto">
                            {filteredEvidence.length === 0 ? (
                                <div className="p-8 text-center text-slate-500">
                                    No evidence found.
                                </div>
                            ) : (
                                filteredEvidence.map((item) => (
                                    <button
                                        key={item.id}
                                        onClick={() => setSelectedId(item.id)}
                                        className={`w-full border-b border-white/5 p-4 text-left transition ${selectedId === item.id
                                                ? "bg-cyan-400/10"
                                                : "hover:bg-white/[0.03]"
                                            }`}
                                    >
                                        <div className="flex items-start justify-between gap-3">
                                            <div className="min-w-0">
                                                <div className="flex items-center gap-2">
                                                    <Database
                                                        size={15}
                                                        className="shrink-0 text-cyan-400"
                                                    />

                                                    <span className="text-xs font-semibold text-cyan-400">
                                                        {item.id}
                                                    </span>
                                                </div>

                                                <h3 className="mt-2 truncate text-sm font-semibold text-white">
                                                    {item.title}
                                                </h3>

                                                <p className="mt-1 text-xs text-slate-500">
                                                    {item.finding} • {item.target}
                                                </p>
                                            </div>

                                            <StatusBadge status={item.severity} />
                                        </div>
                                    </button>
                                ))
                            )}
                        </div>
                    </GlassCard>

                    {/* Evidence Details */}
                    <div className="space-y-6">
                        <GlassCard>
                            <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
                                <div>
                                    <div className="flex flex-wrap items-center gap-3">
                                        <span className="rounded-md border border-cyan-400/20 bg-cyan-400/10 px-2.5 py-1 font-mono text-xs text-cyan-300">
                                            {selectedEvidence.id}
                                        </span>

                                        <StatusBadge status={selectedEvidence.severity} />

                                        <span className="rounded-md border border-white/10 bg-white/5 px-2.5 py-1 text-xs text-slate-400">
                                            {selectedEvidence.module}
                                        </span>
                                    </div>

                                    <h2 className="mt-4 text-2xl font-bold text-white">
                                        {selectedEvidence.title}
                                    </h2>

                                    <p className="mt-2 text-sm text-slate-400">
                                        Evidence associated with{" "}
                                        <span className="text-cyan-400">
                                            {selectedEvidence.finding}
                                        </span>
                                    </p>
                                </div>

                                <ShieldCheck
                                    size={38}
                                    className="text-cyan-400"
                                />
                            </div>
                        </GlassCard>

                        {/* Metadata */}
                        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                            <GlassCard>
                                <p className="text-xs text-slate-500">Target</p>
                                <p className="mt-2 font-mono text-sm text-white">
                                    {selectedEvidence.target}
                                </p>
                            </GlassCard>

                            <GlassCard>
                                <p className="text-xs text-slate-500">Detection Method</p>
                                <p className="mt-2 text-sm text-white">
                                    {selectedEvidence.method}
                                </p>
                            </GlassCard>

                            <GlassCard>
                                <p className="text-xs text-slate-500">Module</p>
                                <p className="mt-2 text-sm text-white">
                                    {selectedEvidence.module}
                                </p>
                            </GlassCard>

                            <GlassCard>
                                <p className="text-xs text-slate-500">Collected</p>
                                <p className="mt-2 text-sm text-white">
                                    {selectedEvidence.timestamp}
                                </p>
                            </GlassCard>
                        </div>

                        {/* Raw Evidence */}
                        <GlassCard>
                            <div className="flex items-center justify-between gap-4">
                                <div>
                                    <h3 className="flex items-center gap-2 font-semibold text-white">
                                        <Terminal size={18} className="text-cyan-400" />
                                        Observed Output
                                    </h3>

                                    <p className="mt-1 text-xs text-slate-500">
                                        Raw technical observation captured by the assessment
                                        module.
                                    </p>
                                </div>

                                <button
                                    onClick={copyOutput}
                                    className="flex items-center gap-2 rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-xs text-slate-300 transition hover:border-cyan-400/30 hover:text-cyan-300"
                                >
                                    {copied ? (
                                        <>
                                            <CheckCircle2 size={15} />
                                            Copied
                                        </>
                                    ) : (
                                        <>
                                            <Copy size={15} />
                                            Copy
                                        </>
                                    )}
                                </button>
                            </div>

                            <div className="mt-5 overflow-x-auto rounded-xl border border-white/10 bg-black/30">
                                <pre className="min-h-[160px] whitespace-pre-wrap p-5 font-mono text-sm leading-7 text-cyan-300">
                                    {selectedEvidence.output}
                                </pre>
                            </div>
                        </GlassCard>

                        {/* Evidence Chain */}
                        <GlassCard>
                            <h3 className="flex items-center gap-2 font-semibold text-white">
                                <Clipboard size={18} className="text-cyan-400" />
                                Evidence Chain
                            </h3>

                            <div className="mt-6 grid gap-4 md:grid-cols-4">
                                {[
                                    {
                                        title: "Collection",
                                        description: "Module executed",
                                        icon: Database,
                                    },
                                    {
                                        title: "Observation",
                                        description: "Technical output",
                                        icon: FileSearch,
                                    },
                                    {
                                        title: "Finding",
                                        description: selectedEvidence.finding,
                                        icon: AlertTriangle,
                                    },
                                    {
                                        title: "Verification",
                                        description: "Retest required",
                                        icon: CheckCircle2,
                                    },
                                ].map((step, index) => {
                                    const Icon = step.icon;

                                    return (
                                        <div
                                            key={step.title}
                                            className="relative rounded-xl border border-white/10 bg-white/[0.025] p-4"
                                        >
                                            <div className="flex h-10 w-10 items-center justify-center rounded-lg border border-cyan-400/20 bg-cyan-400/10">
                                                <Icon
                                                    size={18}
                                                    className="text-cyan-400"
                                                />
                                            </div>

                                            <p className="mt-4 text-sm font-semibold text-white">
                                                {step.title}
                                            </p>

                                            <p className="mt-1 text-xs text-slate-500">
                                                {step.description}
                                            </p>

                                            {index < 3 && (
                                                <div className="absolute right-[-16px] top-1/2 hidden h-px w-8 bg-cyan-400/20 md:block" />
                                            )}
                                        </div>
                                    );
                                })}
                            </div>
                        </GlassCard>

                        {/* Notice */}
                        <div className="rounded-xl border border-cyan-400/10 bg-cyan-400/[0.03] p-4">
                            <p className="text-xs leading-6 text-slate-400">
                                Evidence is retained to support finding validation,
                                risk analysis, remediation decisions, and later
                                verification. Production persistence will be connected
                                to the SurakshaNetra backend and SQLite database.
                            </p>
                        </div>
                    </div>
                </div>
            </div>
        </AppShell>
    );
}
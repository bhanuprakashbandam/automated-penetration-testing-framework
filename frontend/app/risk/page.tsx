"use client";

import {
    AlertTriangle,
    ArrowRight,
    CheckCircle2,
    CircleAlert,
    Clock3,
    ShieldCheck,
    Target,
    TrendingDown,
    Wrench,
} from "lucide-react";
import AppShell from "@/components/layout/AppShell";
import GlassCard from "@/components/ui/GlassCard";
import PageHeader from "@/components/ui/PageHeader";
import StatCard from "@/components/ui/StatCard";
import StatusBadge from "@/components/ui/StatusBadge";

const remediationQueue = [
    {
        id: "FND-001",
        title: "Exposed SSH Service",
        target: "192.168.109.128",
        severity: "critical" as const,
        risk: 9.8,
        impact: "Unauthorized access may be possible if the service is weakly configured.",
        remediation:
            "Restrict SSH exposure, review authentication configuration, and allow access only from trusted administration networks.",
        verification:
            "Re-run service enumeration and confirm that the intended SSH exposure and configuration are in place.",
        status: "open" as const,
    },
    {
        id: "FND-002",
        title: "HTTP Service Detected",
        target: "192.168.109.128",
        severity: "high" as const,
        risk: 8.1,
        impact: "An exposed web service increases the externally reachable attack surface.",
        remediation:
            "Review the web service configuration, remove unnecessary exposure, and apply appropriate hardening.",
        verification:
            "Repeat port and service enumeration and confirm the expected service exposure.",
        status: "open" as const,
    },
    {
        id: "FND-003",
        title: "Missing Security Header",
        target: "192.168.109.128",
        severity: "medium" as const,
        risk: 5.6,
        impact: "Missing browser security controls can reduce protection against certain web-based attacks.",
        remediation:
            "Configure the appropriate HTTP security headers according to the application's requirements.",
        verification:
            "Perform another HTTP header analysis and verify that the expected header is present.",
        status: "pending" as const,
    },
    {
        id: "FND-004",
        title: "TLS Configuration Requires Review",
        target: "192.168.109.130",
        severity: "low" as const,
        risk: 3.2,
        impact: "Weak or outdated TLS configuration can reduce transport security.",
        remediation:
            "Review supported protocols, cipher configuration, certificates, and TLS policy.",
        verification:
            "Run TLS configuration analysis again and verify the hardened configuration.",
        status: "resolved" as const,
    },
];

export default function RiskPage() {
    const critical = remediationQueue.filter(
        (item) => item.severity === "critical"
    ).length;

    const high = remediationQueue.filter(
        (item) => item.severity === "high"
    ).length;

    const medium = remediationQueue.filter(
        (item) => item.severity === "medium"
    ).length;

    const resolved = remediationQueue.filter(
        (item) => item.status === "resolved"
    ).length;

    const remediationProgress = Math.round(
        (resolved / remediationQueue.length) * 100
    );

    return (
        <AppShell>
            <div className="page-enter min-h-screen px-4 py-6 sm:px-6 lg:px-8">
                <PageHeader
                    title="Risk & Remediation"
                    description="Prioritize findings, understand their impact, and track remediation verification."
                    icon={ShieldCheck}
                />

                {/* Summary */}
                <div className="mt-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                    <StatCard
                        title="Overall Risk"
                        value="68"
                        icon={ShieldCheck}
                        description="Contextual risk score"
                    />

                    <StatCard
                        title="Critical"
                        value={critical}
                        icon={AlertTriangle}
                        description="Immediate review"
                    />

                    <StatCard
                        title="High"
                        value={high}
                        icon={CircleAlert}
                        description="Priority findings"
                    />

                    <StatCard
                        title="Resolved"
                        value={resolved}
                        icon={CheckCircle2}
                        description="Verified remediation"
                    />
                </div>

                {/* Risk Overview */}
                <div className="mt-6 grid gap-6 xl:grid-cols-[1.4fr_1fr]">
                    <GlassCard>
                        <div className="flex items-start justify-between">
                            <div>
                                <p className="text-sm font-medium text-slate-400">
                                    Security Risk Overview
                                </p>

                                <div className="mt-2 flex items-end gap-3">
                                    <span className="text-5xl font-bold text-white">
                                        68
                                    </span>

                                    <span className="mb-2 flex items-center gap-1 text-sm text-orange-400">
                                        <TrendingDown size={15} />
                                        Elevated
                                    </span>
                                </div>
                            </div>

                            <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-orange-400/20 bg-orange-400/10">
                                <Target className="text-orange-400" size={22} />
                            </div>
                        </div>

                        <div className="mt-8">
                            <div className="mb-2 flex justify-between text-xs">
                                <span className="text-slate-500">
                                    Current Risk
                                </span>

                                <span className="text-slate-300">
                                    68 / 100
                                </span>
                            </div>

                            <div className="h-3 overflow-hidden rounded-full bg-white/5">
                                <div
                                    className="h-full rounded-full bg-gradient-to-r from-cyan-400 via-blue-500 to-orange-400"
                                    style={{ width: "68%" }}
                                />
                            </div>
                        </div>

                        <div className="mt-8 grid grid-cols-3 gap-3">
                            <div className="rounded-xl border border-white/10 bg-white/[0.025] p-4">
                                <p className="text-xs text-slate-500">
                                    Critical
                                </p>
                                <p className="mt-2 text-xl font-bold text-red-400">
                                    {critical}
                                </p>
                            </div>

                            <div className="rounded-xl border border-white/10 bg-white/[0.025] p-4">
                                <p className="text-xs text-slate-500">
                                    High
                                </p>
                                <p className="mt-2 text-xl font-bold text-orange-400">
                                    {high}
                                </p>
                            </div>

                            <div className="rounded-xl border border-white/10 bg-white/[0.025] p-4">
                                <p className="text-xs text-slate-500">
                                    Medium
                                </p>
                                <p className="mt-2 text-xl font-bold text-yellow-400">
                                    {medium}
                                </p>
                            </div>
                        </div>
                    </GlassCard>

                    {/* Remediation Progress */}
                    <GlassCard>
                        <div className="flex items-center justify-between">
                            <div>
                                <p className="text-sm font-medium text-slate-400">
                                    Remediation Progress
                                </p>

                                <p className="mt-2 text-3xl font-bold text-white">
                                    {remediationProgress}%
                                </p>
                            </div>

                            <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-emerald-400/20 bg-emerald-400/10">
                                <Wrench
                                    size={22}
                                    className="text-emerald-400"
                                />
                            </div>
                        </div>

                        <div className="mt-7 h-3 overflow-hidden rounded-full bg-white/5">
                            <div
                                className="h-full rounded-full bg-emerald-400"
                                style={{
                                    width: `${remediationProgress}%`,
                                }}
                            />
                        </div>

                        <div className="mt-5 flex justify-between text-xs text-slate-500">
                            <span>
                                {resolved} verified
                            </span>

                            <span>
                                {remediationQueue.length - resolved} remaining
                            </span>
                        </div>

                        <div className="mt-6 space-y-3">
                            <div className="flex items-center justify-between rounded-lg border border-white/5 bg-white/[0.02] p-3">
                                <span className="text-sm text-slate-400">
                                    Open
                                </span>

                                <span className="text-sm font-semibold text-white">
                                    {remediationQueue.length - resolved}
                                </span>
                            </div>

                            <div className="flex items-center justify-between rounded-lg border border-white/5 bg-white/[0.02] p-3">
                                <span className="text-sm text-slate-400">
                                    Verified
                                </span>

                                <span className="text-sm font-semibold text-emerald-400">
                                    {resolved}
                                </span>
                            </div>
                        </div>
                    </GlassCard>
                </div>

                {/* Lifecycle */}
                <GlassCard className="mt-6">
                    <div className="flex items-center gap-2">
                        <ShieldCheck
                            size={18}
                            className="text-cyan-400"
                        />

                        <h2 className="font-semibold text-white">
                            Security Lifecycle
                        </h2>
                    </div>

                    <div className="mt-6 grid gap-4 md:grid-cols-5">
                        {[
                            {
                                title: "Finding",
                                description: "Issue detected",
                                icon: AlertTriangle,
                            },
                            {
                                title: "Risk",
                                description: "Impact evaluated",
                                icon: Target,
                            },
                            {
                                title: "Remediation",
                                description: "Fix planned",
                                icon: Wrench,
                            },
                            {
                                title: "Verification",
                                description: "Fix retested",
                                icon: ShieldCheck,
                            },
                            {
                                title: "Resolved",
                                description: "Risk reduced",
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

                                    {index < 4 && (
                                        <ArrowRight
                                            size={16}
                                            className="absolute right-[-10px] top-1/2 hidden -translate-y-1/2 text-cyan-400/40 md:block"
                                        />
                                    )}
                                </div>
                            );
                        })}
                    </div>
                </GlassCard>

                {/* Queue */}
                <div className="mt-6">
                    <div className="mb-4 flex items-center justify-between">
                        <div>
                            <h2 className="text-lg font-semibold text-white">
                                Remediation Queue
                            </h2>

                            <p className="mt-1 text-sm text-slate-500">
                                Findings requiring remediation or verification.
                            </p>
                        </div>

                        <span className="rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-xs text-slate-400">
                            {remediationQueue.length} findings
                        </span>
                    </div>

                    <div className="space-y-4">
                        {remediationQueue.map((item) => (
                            <GlassCard key={item.id}>
                                <div className="flex flex-col gap-5">
                                    {/* Header */}
                                    <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
                                        <div>
                                            <div className="flex flex-wrap items-center gap-2">
                                                <span className="font-mono text-xs text-cyan-400">
                                                    {item.id}
                                                </span>

                                                <StatusBadge status={item.severity} />

                                                <StatusBadge status={item.status} />
                                            </div>

                                            <h3 className="mt-3 text-lg font-semibold text-white">
                                                {item.title}
                                            </h3>

                                            <p className="mt-1 font-mono text-xs text-slate-500">
                                                Target: {item.target}
                                            </p>
                                        </div>

                                        <div className="flex items-center gap-3">
                                            <div className="text-right">
                                                <p className="text-xs text-slate-500">
                                                    Risk Score
                                                </p>

                                                <p className="text-xl font-bold text-white">
                                                    {item.risk}
                                                </p>
                                            </div>

                                            {item.status === "resolved" ? (
                                                <CheckCircle2
                                                    size={28}
                                                    className="text-emerald-400"
                                                />
                                            ) : (
                                                <Clock3
                                                    size={28}
                                                    className="text-orange-400"
                                                />
                                            )}
                                        </div>
                                    </div>

                                    {/* Details */}
                                    <div className="grid gap-4 lg:grid-cols-3">
                                        <div className="rounded-xl border border-white/10 bg-white/[0.025] p-4">
                                            <div className="flex items-center gap-2">
                                                <AlertTriangle
                                                    size={16}
                                                    className="text-orange-400"
                                                />

                                                <p className="text-sm font-semibold text-white">
                                                    Impact
                                                </p>
                                            </div>

                                            <p className="mt-3 text-sm leading-6 text-slate-400">
                                                {item.impact}
                                            </p>
                                        </div>

                                        <div className="rounded-xl border border-white/10 bg-white/[0.025] p-4">
                                            <div className="flex items-center gap-2">
                                                <Wrench
                                                    size={16}
                                                    className="text-cyan-400"
                                                />

                                                <p className="text-sm font-semibold text-white">
                                                    Remediation
                                                </p>
                                            </div>

                                            <p className="mt-3 text-sm leading-6 text-slate-400">
                                                {item.remediation}
                                            </p>
                                        </div>

                                        <div className="rounded-xl border border-white/10 bg-white/[0.025] p-4">
                                            <div className="flex items-center gap-2">
                                                <ShieldCheck
                                                    size={16}
                                                    className="text-emerald-400"
                                                />

                                                <p className="text-sm font-semibold text-white">
                                                    Verification
                                                </p>
                                            </div>

                                            <p className="mt-3 text-sm leading-6 text-slate-400">
                                                {item.verification}
                                            </p>
                                        </div>
                                    </div>
                                </div>
                            </GlassCard>
                        ))}
                    </div>
                </div>

                {/* Footer Notice */}
                <div className="mt-6 rounded-xl border border-cyan-400/10 bg-cyan-400/[0.03] p-4">
                    <p className="text-xs leading-6 text-slate-400">
                        Risk values shown here are SurakshaNetra contextual
                        assessment values for the demonstration interface. They
                        should not be treated as a replacement for standardized
                        vulnerability scoring. Final risk calculation will be
                        connected to the backend assessment engine.
                    </p>
                </div>
            </div>
        </AppShell>
    );
}
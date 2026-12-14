"use client";

import { motion } from "framer-motion";
import Link from "next/link";
import {
    ArrowLeft,
    ArrowRight,
    Download,
    FileText,
    Shield,
    ShieldAlert,
    ShieldCheck,
    Server,
    Network,
    Globe2,
    Wifi,
    Smartphone,
    CheckCircle2,
    AlertTriangle,
    Eye,
    Wrench,
    Clock3,
} from "lucide-react";

const findings = [
    {
        title: "Outdated Service Detected",
        asset: "192.168.109.128",
        severity: "Critical",
        cvss: "9.8",
        description: "An outdated network service requires immediate review.",
    },
    {
        title: "Weak Service Configuration",
        asset: "192.168.109.128:23",
        severity: "High",
        cvss: "8.1",
        description: "A potentially insecure service configuration was observed.",
    },
    {
        title: "Missing Security Headers",
        asset: "demo.local",
        severity: "Medium",
        cvss: "5.3",
        description: "Recommended HTTP security headers were not observed.",
    },
    {
        title: "Exposed Service",
        asset: "192.168.109.128:512",
        severity: "High",
        cvss: "7.5",
        description: "A network service is exposed and should be reviewed.",
    },
];

export default function AssessmentResultsPage() {
    return (
        <main className="min-h-screen bg-[#030712] text-white">
            {/* Header */}
            <header className="flex h-20 items-center justify-between border-b border-white/10 bg-[#030712]/90 px-6 backdrop-blur-xl lg:px-10">
                <div className="flex items-center gap-4">
                    <Link
                        href="/dashboard"
                        className="flex h-10 w-10 items-center justify-center rounded-xl border border-white/10 bg-white/[0.03] text-slate-400 transition hover:border-cyan-400/30 hover:text-cyan-400"
                    >
                        <ArrowLeft size={18} />
                    </Link>

                    <div>
                        <p className="text-xs uppercase tracking-widest text-cyan-400">
                            Assessment Engine
                        </p>

                        <h1 className="mt-1 text-xl font-bold">
                            Assessment Results
                        </h1>
                    </div>
                </div>

                <div className="flex items-center gap-3">
                    <button className="hidden items-center gap-2 rounded-xl border border-white/10 bg-white/[0.03] px-4 py-2.5 text-sm text-slate-400 transition hover:border-cyan-400/30 hover:text-white md:flex">
                        <Download size={16} />
                        Export Report
                    </button>

                    <div className="flex h-10 w-10 items-center justify-center rounded-full border border-white/10 bg-white/[0.03]">
                        <ShieldCheck size={18} className="text-cyan-400" />
                    </div>
                </div>
            </header>

            <div className="mx-auto max-w-7xl space-y-7 p-6 lg:p-8">
                {/* Assessment summary */}
                <motion.section
                    initial={{ opacity: 0, y: 15 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="rounded-2xl border border-white/10 bg-white/[0.035] p-6 lg:p-8"
                >
                    <div className="flex flex-col justify-between gap-6 lg:flex-row lg:items-center">
                        <div>
                            <div className="flex flex-wrap items-center gap-3">
                                <span className="flex items-center gap-2 rounded-full bg-emerald-400/10 px-3 py-1.5 text-xs text-emerald-400">
                                    <CheckCircle2 size={14} />
                                    Completed
                                </span>

                                <span className="text-xs text-slate-600">
                                    ASM-C961942D
                                </span>
                            </div>

                            <h2 className="mt-4 text-2xl font-bold lg:text-3xl">
                                Internal Network Security Assessment
                            </h2>

                            <div className="mt-3 flex flex-wrap gap-5 text-xs text-slate-500">
                                <span className="flex items-center gap-2">
                                    <Server size={14} />
                                    192.168.109.0/24
                                </span>

                                <span className="flex items-center gap-2">
                                    <Clock3 size={14} />
                                    Completed in 18.83s
                                </span>

                                <span className="flex items-center gap-2">
                                    <Shield size={14} />
                                    5 modules
                                </span>
                            </div>
                        </div>

                        <div className="flex h-32 w-32 shrink-0 flex-col items-center justify-center rounded-full border-8 border-orange-400/20">
                            <span className="text-3xl font-bold text-orange-400">
                                68
                            </span>

                            <span className="text-[10px] uppercase tracking-wider text-slate-600">
                                Risk Score
                            </span>
                        </div>
                    </div>
                </motion.section>

                {/* Stats */}
                <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
                    <ResultStat
                        icon={<Server size={20} />}
                        label="Assets"
                        value="12"
                    />

                    <ResultStat
                        icon={<Network size={20} />}
                        label="Services"
                        value="30"
                    />

                    <ResultStat
                        icon={<ShieldAlert size={20} />}
                        label="Findings"
                        value="12"
                    />

                    <ResultStat
                        icon={<Eye size={20} />}
                        label="Evidence"
                        value="30"
                    />

                    <ResultStat
                        icon={<Wrench size={20} />}
                        label="Remediations"
                        value="12"
                    />
                </div>

                {/* Risk distribution */}
                <div className="grid gap-6 xl:grid-cols-[1fr_1.4fr]">
                    <section className="rounded-2xl border border-white/10 bg-white/[0.035] p-6">
                        <div className="mb-6">
                            <p className="text-xs uppercase tracking-widest text-cyan-400">
                                Risk Analysis
                            </p>

                            <h3 className="mt-1 text-xl font-bold">
                                Severity Distribution
                            </h3>
                        </div>

                        <div className="space-y-5">
                            <SeverityBar
                                label="Critical"
                                count={1}
                                percentage={8}
                                type="critical"
                            />

                            <SeverityBar
                                label="High"
                                count={2}
                                percentage={17}
                                type="high"
                            />

                            <SeverityBar
                                label="Medium"
                                count={4}
                                percentage={33}
                                type="medium"
                            />

                            <SeverityBar
                                label="Low"
                                count={5}
                                percentage={42}
                                type="low"
                            />
                        </div>

                        <div className="mt-7 rounded-xl border border-orange-400/10 bg-orange-400/[0.03] p-4">
                            <div className="flex gap-3">
                                <AlertTriangle
                                    size={18}
                                    className="mt-0.5 text-orange-400"
                                />

                                <div>
                                    <p className="text-sm font-medium text-orange-300">
                                        Overall Risk: Critical
                                    </p>

                                    <p className="mt-1 text-xs leading-5 text-slate-500">
                                        The assessment contains findings that require
                                        prioritized security review.
                                    </p>
                                </div>
                            </div>
                        </div>
                    </section>

                    {/* Modules */}
                    <section className="rounded-2xl border border-white/10 bg-white/[0.035] p-6">
                        <div className="mb-6">
                            <p className="text-xs uppercase tracking-widest text-cyan-400">
                                Execution Summary
                            </p>

                            <h3 className="mt-1 text-xl font-bold">
                                Module Results
                            </h3>
                        </div>

                        <div className="grid gap-3 sm:grid-cols-2">
                            <ModuleResult
                                icon={<Network size={19} />}
                                name="Network"
                                findings="8 findings"
                            />

                            <ModuleResult
                                icon={<Globe2 size={19} />}
                                name="Web"
                                findings="2 findings"
                            />

                            <ModuleResult
                                icon={<Wifi size={19} />}
                                name="Wi-Fi"
                                findings="1 finding"
                            />

                            <ModuleResult
                                icon={<Smartphone size={19} />}
                                name="Mobile"
                                findings="0 findings"
                            />

                            <ModuleResult
                                icon={<ShieldAlert size={19} />}
                                name="Vulnerability"
                                findings="12 findings"
                            />

                            <div className="flex items-center gap-3 rounded-xl border border-emerald-400/10 bg-emerald-400/[0.03] p-4">
                                <CheckCircle2
                                    size={19}
                                    className="text-emerald-400"
                                />

                                <div>
                                    <p className="text-sm font-medium">
                                        Execution Complete
                                    </p>

                                    <p className="text-xs text-slate-600">
                                        All selected modules finished
                                    </p>
                                </div>
                            </div>
                        </div>
                    </section>
                </div>

                {/* Findings */}
                <section>
                    <div className="mb-5 flex flex-col justify-between gap-3 sm:flex-row sm:items-end">
                        <div>
                            <p className="text-xs uppercase tracking-widest text-cyan-400">
                                Security Findings
                            </p>

                            <h3 className="mt-1 text-xl font-bold">
                                Findings Detected
                            </h3>
                        </div>

                        <Link
                            href="/findings"
                            className="flex items-center gap-1 text-sm text-cyan-400"
                        >
                            View all findings
                            <ArrowRight size={16} />
                        </Link>
                    </div>

                    <div className="overflow-hidden rounded-2xl border border-white/10 bg-white/[0.035]">
                        <div className="hidden grid-cols-[2fr_1.2fr_0.7fr_0.7fr_0.3fr] border-b border-white/10 px-6 py-4 text-xs uppercase tracking-wider text-slate-600 md:grid">
                            <span>Finding</span>
                            <span>Asset</span>
                            <span>Severity</span>
                            <span>CVSS</span>
                            <span />
                        </div>

                        {findings.map((finding, index) => (
                            <motion.div
                                key={finding.title}
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                                transition={{ delay: index * 0.08 }}
                                className="grid gap-4 border-b border-white/5 px-6 py-5 last:border-0 md:grid-cols-[2fr_1.2fr_0.7fr_0.7fr_0.3fr] md:items-center"
                            >
                                <div>
                                    <p className="font-medium text-slate-200">
                                        {finding.title}
                                    </p>

                                    <p className="mt-1 text-xs text-slate-600">
                                        {finding.description}
                                    </p>
                                </div>

                                <span className="text-xs text-slate-500">
                                    {finding.asset}
                                </span>

                                <SeverityBadge severity={finding.severity} />

                                <span className="text-sm font-semibold text-slate-300">
                                    {finding.cvss}
                                </span>

                                <button className="flex h-8 w-8 items-center justify-center rounded-lg border border-white/10 text-slate-500 transition hover:border-cyan-400/30 hover:text-cyan-400">
                                    <ArrowRight size={15} />
                                </button>
                            </motion.div>
                        ))}
                    </div>
                </section>

                {/* Evidence + Remediation */}
                <div className="grid gap-6 lg:grid-cols-2">
                    <InfoCard
                        icon={<Eye size={21} />}
                        title="Evidence Collected"
                        description="Every security finding is associated with observable evidence collected during the assessment."
                        items={[
                            "30 evidence records",
                            "Network service observations",
                            "Configuration observations",
                            "HTTP security observations",
                        ]}
                        button="View Evidence"
                        href="/evidence"
                    />

                    <InfoCard
                        icon={<Wrench size={21} />}
                        title="Remediation Actions"
                        description="Review recommended actions and track verification after fixes are applied."
                        items={[
                            "12 remediation recommendations",
                            "Priority based on risk",
                            "Fix verification supported",
                            "Retest workflow available",
                        ]}
                        button="View Remediation"
                        href="/risk"
                    />
                </div>

                {/* Report actions */}
                <section className="rounded-2xl border border-cyan-400/10 bg-cyan-400/[0.025] p-6 lg:p-8">
                    <div className="flex flex-col justify-between gap-6 lg:flex-row lg:items-center">
                        <div className="flex gap-4">
                            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-cyan-400/10 text-cyan-400">
                                <FileText size={22} />
                            </div>

                            <div>
                                <h3 className="font-semibold">
                                    Assessment Report Ready
                                </h3>

                                <p className="mt-1 max-w-xl text-sm text-slate-500">
                                    Generate a technical or executive report containing
                                    scope, assets, findings, evidence, risk and remediation.
                                </p>
                            </div>
                        </div>

                        <div className="flex flex-wrap gap-3">
                            <button className="flex items-center gap-2 rounded-xl border border-white/10 px-5 py-3 text-sm text-slate-300 transition hover:border-cyan-400/30 hover:text-white">
                                <Download size={17} />
                                PDF Report
                            </button>

                            <Link
                                href="/reports"
                                className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 px-5 py-3 text-sm font-semibold"
                            >
                                <FileText size={17} />
                                Report Center
                            </Link>
                        </div>
                    </div>
                </section>

                <footer className="border-t border-white/10 pt-6 text-center text-xs text-slate-600">
                    SurakshaNetra • Evidence-Based Security Assessment
                </footer>
            </div>
        </main>
    );
}

function ResultStat({
    icon,
    label,
    value,
}: {
    icon: React.ReactNode;
    label: string;
    value: string;
}) {
    return (
        <div className="rounded-2xl border border-white/10 bg-white/[0.035] p-5">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-cyan-400/10 text-cyan-400">
                {icon}
            </div>

            <p className="mt-4 text-xs text-slate-600">
                {label}
            </p>

            <p className="mt-1 text-2xl font-bold">
                {value}
            </p>
        </div>
    );
}

function SeverityBar({
    label,
    count,
    percentage,
    type,
}: {
    label: string;
    count: number;
    percentage: number;
    type: "critical" | "high" | "medium" | "low";
}) {
    const styles = {
        critical: "bg-red-400",
        high: "bg-orange-400",
        medium: "bg-yellow-400",
        low: "bg-cyan-400",
    };

    return (
        <div>
            <div className="mb-2 flex items-center justify-between text-xs">
                <span className="text-slate-400">
                    {label}
                </span>

                <span className="text-slate-600">
                    {count} findings
                </span>
            </div>

            <div className="h-2 overflow-hidden rounded-full bg-white/5">
                <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${percentage}%` }}
                    transition={{ duration: 0.8 }}
                    className={`h-full rounded-full ${styles[type]}`}
                />
            </div>
        </div>
    );
}

function ModuleResult({
    icon,
    name,
    findings,
}: {
    icon: React.ReactNode;
    name: string;
    findings: string;
}) {
    return (
        <div className="flex items-center gap-3 rounded-xl border border-white/5 bg-black/20 p-4">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-cyan-400/10 text-cyan-400">
                {icon}
            </div>

            <div>
                <p className="text-sm font-medium">
                    {name}
                </p>

                <p className="mt-1 text-xs text-slate-600">
                    {findings}
                </p>
            </div>

            <CheckCircle2
                size={16}
                className="ml-auto text-emerald-400"
            />
        </div>
    );
}

function SeverityBadge({
    severity,
}: {
    severity: string;
}) {
    const styles: Record<string, string> = {
        Critical:
            "bg-red-400/10 text-red-400 border-red-400/20",
        High:
            "bg-orange-400/10 text-orange-400 border-orange-400/20",
        Medium:
            "bg-yellow-400/10 text-yellow-400 border-yellow-400/20",
        Low:
            "bg-cyan-400/10 text-cyan-400 border-cyan-400/20",
    };

    return (
        <span
            className={`w-fit rounded-full border px-2.5 py-1 text-[10px] font-medium ${styles[severity]}`}
        >
            {severity}
        </span>
    );
}

function InfoCard({
    icon,
    title,
    description,
    items,
    button,
    href,
}: {
    icon: React.ReactNode;
    title: string;
    description: string;
    items: string[];
    button: string;
    href: string;
}) {
    return (
        <div className="rounded-2xl border border-white/10 bg-white/[0.035] p-6">
            <div className="flex items-start gap-4">
                <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-cyan-400/10 text-cyan-400">
                    {icon}
                </div>

                <div>
                    <h3 className="font-semibold">
                        {title}
                    </h3>

                    <p className="mt-1 text-xs leading-5 text-slate-500">
                        {description}
                    </p>
                </div>
            </div>

            <div className="mt-5 space-y-3">
                {items.map((item) => (
                    <div
                        key={item}
                        className="flex items-center gap-2 text-xs text-slate-500"
                    >
                        <CheckCircle2
                            size={14}
                            className="text-emerald-400"
                        />

                        {item}
                    </div>
                ))}
            </div>

            <Link
                href={href}
                className="mt-6 flex w-fit items-center gap-2 text-sm text-cyan-400"
            >
                {button}
                <ArrowRight size={15} />
            </Link>
        </div>
    );
}
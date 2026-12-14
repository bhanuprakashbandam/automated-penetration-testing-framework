"use client";

import { motion } from "framer-motion";
import Link from "next/link";
import {
    ArrowLeft,
    ArrowRight,
    CheckCircle2,
    Clock3,
    Code2,
    Eye,
    FileText,
    ShieldAlert,
    Target,
    Wrench,
} from "lucide-react";

export default function FindingDetailsPage() {
    return (
        <main className="min-h-screen bg-[#030712] text-white">
            <header className="flex h-20 items-center justify-between border-b border-white/10 bg-[#030712]/90 px-6 backdrop-blur-xl lg:px-10">
                <div className="flex items-center gap-4">
                    <Link
                        href="/findings"
                        className="flex h-10 w-10 items-center justify-center rounded-xl border border-white/10 bg-white/[0.03] text-slate-400 hover:border-cyan-400/30 hover:text-cyan-400"
                    >
                        <ArrowLeft size={18} />
                    </Link>

                    <div>
                        <p className="text-xs uppercase tracking-widest text-cyan-400">
                            Finding Details
                        </p>

                        <h1 className="mt-1 text-xl font-bold">
                            FND-001
                        </h1>
                    </div>
                </div>

                <span className="rounded-full bg-red-400/10 px-3 py-2 text-xs text-red-400">
                    Critical
                </span>
            </header>

            <div className="mx-auto max-w-7xl space-y-7 p-6 lg:p-8">
                {/* Hero */}
                <motion.section
                    initial={{ opacity: 0, y: 15 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="rounded-2xl border border-red-400/10 bg-red-400/[0.025] p-6 lg:p-8"
                >
                    <div className="flex flex-col justify-between gap-6 lg:flex-row">
                        <div>
                            <div className="flex flex-wrap items-center gap-3">
                                <span className="rounded-full border border-red-400/20 bg-red-400/10 px-3 py-1.5 text-xs text-red-400">
                                    Critical
                                </span>

                                <span className="font-mono text-xs text-slate-600">
                                    FND-001
                                </span>

                                <span className="rounded-full bg-orange-400/10 px-3 py-1.5 text-xs text-orange-400">
                                    Open
                                </span>
                            </div>

                            <h2 className="mt-5 text-3xl font-bold">
                                Outdated Service Detected
                            </h2>

                            <p className="mt-3 max-w-3xl text-sm leading-6 text-slate-500">
                                An outdated service version was identified during
                                authorized service enumeration. The observed service
                                should be reviewed and upgraded according to the
                                organization's security baseline.
                            </p>

                            <div className="mt-5 flex flex-wrap gap-5 text-xs text-slate-500">
                                <span>
                                    Asset:{" "}
                                    <strong className="text-slate-300">
                                        192.168.109.128
                                    </strong>
                                </span>

                                <span>
                                    Service:{" "}
                                    <strong className="text-slate-300">
                                        vsftpd 2.3.4
                                    </strong>
                                </span>

                                <span>
                                    Module:{" "}
                                    <strong className="text-slate-300">
                                        Network
                                    </strong>
                                </span>
                            </div>
                        </div>

                        <div className="flex h-32 w-32 shrink-0 flex-col items-center justify-center rounded-full border-8 border-red-400/20">
                            <span className="text-4xl font-bold text-red-400">
                                9.8
                            </span>

                            <span className="text-[10px] uppercase tracking-widest text-slate-600">
                                CVSS
                            </span>
                        </div>
                    </div>
                </motion.section>

                {/* Risk cards */}
                <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                    <MetricCard
                        icon={<Target size={19} />}
                        label="Asset"
                        value="192.168.109.128"
                    />

                    <MetricCard
                        icon={<ShieldAlert size={19} />}
                        label="Severity"
                        value="Critical"
                    />

                    <MetricCard
                        icon={<Eye size={19} />}
                        label="Evidence"
                        value="4 records"
                    />

                    <MetricCard
                        icon={<Clock3 size={19} />}
                        label="Detected"
                        value="Today"
                    />
                </div>

                {/* Main content */}
                <div className="grid gap-6 xl:grid-cols-[1.5fr_1fr]">
                    {/* Evidence */}
                    <section className="rounded-2xl border border-white/10 bg-white/[0.035] p-6">
                        <SectionHeader
                            icon={<Eye size={20} />}
                            title="Evidence"
                            subtitle="Observable information collected during assessment"
                        />

                        <div className="mt-6 space-y-4">
                            <EvidenceRow
                                label="Observed Service"
                                value="vsftpd 2.3.4"
                            />

                            <EvidenceRow
                                label="Target"
                                value="192.168.109.128:21"
                            />

                            <EvidenceRow
                                label="Detection Method"
                                value="Service Version Enumeration"
                            />

                            <EvidenceRow
                                label="Module"
                                value="Network Assessment"
                            />
                        </div>

                        <div className="mt-6 rounded-xl border border-cyan-400/10 bg-black/20 p-5">
                            <div className="mb-3 flex items-center gap-2">
                                <Code2
                                    size={17}
                                    className="text-cyan-400"
                                />

                                <span className="text-xs uppercase tracking-wider text-cyan-400">
                                    Evidence Output
                                </span>
                            </div>

                            <pre className="overflow-x-auto whitespace-pre-wrap font-mono text-xs leading-6 text-slate-500">
                                {`Target: 192.168.109.128
Port: 21
Protocol: FTP
Service: vsftpd
Version: 2.3.4
State: open`}
                            </pre>
                        </div>
                    </section>

                    {/* Risk */}
                    <section className="rounded-2xl border border-white/10 bg-white/[0.035] p-6">
                        <SectionHeader
                            icon={<ShieldAlert size={20} />}
                            title="Risk Analysis"
                            subtitle="Contextual security assessment"
                        />

                        <div className="mt-6 space-y-5">
                            <RiskItem
                                label="CVSS"
                                value="9.8"
                            />

                            <RiskItem
                                label="Exposure"
                                value="High"
                            />

                            <RiskItem
                                label="Confidence"
                                value="High"
                            />

                            <RiskItem
                                label="Evidence Quality"
                                value="Strong"
                            />

                            <RiskItem
                                label="Asset Importance"
                                value="High"
                            />
                        </div>

                        <div className="mt-6 rounded-xl border border-red-400/10 bg-red-400/[0.03] p-4">
                            <p className="text-sm font-medium text-red-300">
                                Risk Context
                            </p>

                            <p className="mt-2 text-xs leading-5 text-slate-500">
                                The observed service is exposed on the assessed
                                target and should be reviewed against the approved
                                security baseline.
                            </p>
                        </div>
                    </section>
                </div>

                {/* Impact */}
                <section className="rounded-2xl border border-white/10 bg-white/[0.035] p-6 lg:p-8">
                    <SectionHeader
                        icon={<ShieldAlert size={20} />}
                        title="Potential Impact"
                        subtitle="Why this finding matters"
                    />

                    <div className="mt-6 grid gap-4 md:grid-cols-3">
                        <ImpactCard
                            title="Exposure"
                            text="An outdated network service may increase the attack surface."
                        />

                        <ImpactCard
                            title="Security Risk"
                            text="Known weaknesses associated with older software should be evaluated."
                        />

                        <ImpactCard
                            title="Operational Risk"
                            text="Unmaintained services can create security and support concerns."
                        />
                    </div>
                </section>

                {/* Remediation */}
                <section className="rounded-2xl border border-white/10 bg-white/[0.035] p-6 lg:p-8">
                    <SectionHeader
                        icon={<Wrench size={20} />}
                        title="Remediation"
                        subtitle="Recommended corrective action"
                    />

                    <div className="mt-6 grid gap-6 lg:grid-cols-2">
                        <div>
                            <h3 className="text-sm font-semibold">
                                Recommended Actions
                            </h3>

                            <div className="mt-4 space-y-3">
                                <Action
                                    number="01"
                                    text="Review whether the identified service is required."
                                />

                                <Action
                                    number="02"
                                    text="Upgrade the service to an organization-approved supported version."
                                />

                                <Action
                                    number="03"
                                    text="Restrict unnecessary network exposure using appropriate access controls."
                                />

                                <Action
                                    number="04"
                                    text="Retest the service after remediation."
                                />
                            </div>
                        </div>

                        <div className="rounded-xl border border-white/5 bg-black/20 p-5">
                            <div className="flex items-center gap-2">
                                <FileText
                                    size={17}
                                    className="text-cyan-400"
                                />

                                <span className="text-sm font-semibold">
                                    Verification Plan
                                </span>
                            </div>

                            <p className="mt-3 text-xs leading-6 text-slate-500">
                                After remediation, perform a new authorized assessment
                                and confirm that the affected service version and
                                exposure state have changed as expected.
                            </p>

                            <button className="mt-5 flex items-center gap-2 rounded-xl border border-cyan-400/20 bg-cyan-400/5 px-4 py-2.5 text-sm text-cyan-400 transition hover:bg-cyan-400/10">
                                Start Verification
                                <ArrowRight size={15} />
                            </button>
                        </div>
                    </div>
                </section>

                {/* Timeline */}
                <section className="rounded-2xl border border-white/10 bg-white/[0.035] p-6">
                    <SectionHeader
                        icon={<Clock3 size={20} />}
                        title="Finding Timeline"
                        subtitle="Assessment and remediation history"
                    />

                    <div className="mt-7 space-y-6">
                        <TimelineItem
                            title="Finding Detected"
                            description="Evidence collected during network assessment."
                            time="Today, 10:21"
                            active
                        />

                        <TimelineItem
                            title="Risk Calculated"
                            description="Severity and contextual risk were calculated."
                            time="Today, 10:21"
                            active
                        />

                        <TimelineItem
                            title="Remediation Pending"
                            description="Recommended corrective action is awaiting review."
                            time="Current"
                        />

                        <TimelineItem
                            title="Verification"
                            description="Will be performed after remediation."
                            time="Pending"
                        />
                    </div>
                </section>

                {/* Bottom actions */}
                <div className="flex flex-col justify-between gap-4 border-t border-white/10 pt-6 sm:flex-row sm:items-center">
                    <Link
                        href="/findings"
                        className="flex items-center gap-2 text-sm text-slate-500 hover:text-white"
                    >
                        <ArrowLeft size={16} />
                        Back to Findings
                    </Link>

                    <div className="flex flex-wrap gap-3">
                        <button className="flex items-center gap-2 rounded-xl border border-white/10 px-5 py-3 text-sm text-slate-400 hover:text-white">
                            Mark In Review
                        </button>

                        <button className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 px-5 py-3 text-sm font-semibold">
                            <Wrench size={17} />
                            Remediation
                        </button>
                    </div>
                </div>

                <footer className="border-t border-white/10 pt-6 text-center text-xs text-slate-600">
                    SurakshaNetra • Evidence → Risk → Remediation → Verification
                </footer>
            </div>
        </main>
    );
}

function MetricCard({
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

            <p className="mt-1 truncate text-sm font-semibold text-slate-300">
                {value}
            </p>
        </div>
    );
}

function SectionHeader({
    icon,
    title,
    subtitle,
}: {
    icon: React.ReactNode;
    title: string;
    subtitle: string;
}) {
    return (
        <div className="flex items-start gap-3">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-cyan-400/10 text-cyan-400">
                {icon}
            </div>

            <div>
                <h3 className="font-semibold">
                    {title}
                </h3>

                <p className="mt-1 text-xs text-slate-600">
                    {subtitle}
                </p>
            </div>
        </div>
    );
}

function EvidenceRow({
    label,
    value,
}: {
    label: string;
    value: string;
}) {
    return (
        <div className="flex flex-col justify-between gap-1 rounded-xl border border-white/5 bg-black/20 p-4 sm:flex-row sm:items-center">
            <span className="text-xs text-slate-600">
                {label}
            </span>

            <span className="font-mono text-xs text-slate-300">
                {value}
            </span>
        </div>
    );
}

function RiskItem({
    label,
    value,
}: {
    label: string;
    value: string;
}) {
    return (
        <div className="flex items-center justify-between border-b border-white/5 pb-4">
            <span className="text-xs text-slate-500">
                {label}
            </span>

            <span className="text-sm font-medium text-slate-300">
                {value}
            </span>
        </div>
    );
}

function ImpactCard({
    title,
    text,
}: {
    title: string;
    text: string;
}) {
    return (
        <div className="rounded-xl border border-white/5 bg-black/20 p-5">
            <h4 className="text-sm font-semibold">
                {title}
            </h4>

            <p className="mt-2 text-xs leading-5 text-slate-500">
                {text}
            </p>
        </div>
    );
}

function Action({
    number,
    text,
}: {
    number: string;
    text: string;
}) {
    return (
        <div className="flex gap-4 rounded-xl border border-white/5 bg-black/20 p-4">
            <span className="font-mono text-xs text-cyan-400">
                {number}
            </span>

            <p className="text-xs leading-5 text-slate-400">
                {text}
            </p>
        </div>
    );
}

function TimelineItem({
    title,
    description,
    time,
    active = false,
}: {
    title: string;
    description: string;
    time: string;
    active?: boolean;
}) {
    return (
        <div className="flex gap-4">
            <div className="flex flex-col items-center">
                <div
                    className={`flex h-8 w-8 items-center justify-center rounded-full ${active
                            ? "bg-cyan-400/10 text-cyan-400"
                            : "bg-white/[0.04] text-slate-700"
                        }`}
                >
                    {active ? (
                        <CheckCircle2 size={16} />
                    ) : (
                        <Clock3 size={16} />
                    )}
                </div>

                <div className="mt-2 h-full w-px bg-white/5" />
            </div>

            <div className="pb-5">
                <div className="flex flex-wrap items-center gap-3">
                    <h4 className="text-sm font-semibold">
                        {title}
                    </h4>

                    <span className="text-[10px] text-slate-700">
                        {time}
                    </span>
                </div>

                <p className="mt-1 text-xs text-slate-500">
                    {description}
                </p>
            </div>
        </div>
    );
}
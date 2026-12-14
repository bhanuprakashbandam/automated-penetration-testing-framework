"use client";

import Link from "next/link";
import { BookOpen, ChevronRight, CircleHelp, ShieldCheck } from "lucide-react";
import AppShell from "@/components/layout/AppShell";
import GlassCard from "@/components/ui/GlassCard";

const guides = [
    {
        title: "Getting Started",
        description: "Learn how to use SurakshaNetra.",
    },
    {
        title: "Create an Assessment",
        description: "Define scope and select assessment modules.",
    },
    {
        title: "Understand Findings",
        description: "Review evidence, risk and remediation.",
    },
    {
        title: "Generate Reports",
        description: "Create technical and executive reports.",
    },
];

const faqs = [
    {
        question: "What is SurakshaNetra?",
        answer:
            "SurakshaNetra is a unified security assessment platform that organizes assessment results, evidence, findings, risk and remediation.",
    },
    {
        question: "Which modules are available?",
        answer:
            "The platform is designed around Network, Web, Wi-Fi, Mobile, Vulnerability and Host & Password assessment modules.",
    },
    {
        question: "Can I run assessments on any system?",
        answer:
            "Assessments should only be performed against systems and networks for which you have explicit authorization.",
    },
];

export default function HelpPage() {
    return (
        <AppShell>
            <div className="page-enter p-6 lg:p-8">
                <div className="mx-auto max-w-7xl">
                    <div className="mb-8">
                        <div className="mb-2 text-xs font-semibold uppercase tracking-[0.25em] text-cyan-400">
                            Security Console
                        </div>

                        <h1 className="text-3xl font-bold text-white">
                            Help & Documentation
                        </h1>

                        <p className="mt-2 text-sm text-slate-400">
                            Learn how to use SurakshaNetra and understand the assessment workflow.
                        </p>
                    </div>

                    <GlassCard className="mb-6 p-6">
                        <div className="flex items-start gap-4">
                            <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-cyan-400/20 bg-cyan-400/10">
                                <BookOpen className="h-6 w-6 text-cyan-400" />
                            </div>

                            <div>
                                <h2 className="text-lg font-semibold text-white">
                                    SurakshaNetra Documentation
                                </h2>

                                <p className="mt-1 text-sm text-slate-400">
                                    Use the guides below to understand the platform workflow,
                                    modules and security assessment process.
                                </p>
                            </div>
                        </div>
                    </GlassCard>

                    <section>
                        <div className="mb-4">
                            <h2 className="text-lg font-semibold text-white">
                                Quick Guides
                            </h2>

                            <p className="text-sm text-slate-500">
                                Common tasks inside the security console.
                            </p>
                        </div>

                        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
                            {guides.map((guide) => (
                                <GlassCard
                                    key={guide.title}
                                    className="p-5 transition hover:border-cyan-400/30"
                                >
                                    <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-lg bg-cyan-400/10">
                                        <BookOpen className="h-5 w-5 text-cyan-400" />
                                    </div>

                                    <h3 className="font-semibold text-white">
                                        {guide.title}
                                    </h3>

                                    <p className="mt-2 text-sm leading-6 text-slate-400">
                                        {guide.description}
                                    </p>

                                    <div className="mt-4 flex items-center gap-1 text-xs font-medium text-cyan-400">
                                        Read guide
                                        <ChevronRight className="h-4 w-4" />
                                    </div>
                                </GlassCard>
                            ))}
                        </div>
                    </section>

                    <div className="mt-8 grid gap-6 lg:grid-cols-2">
                        <GlassCard className="p-6">
                            <div className="mb-5 flex items-center gap-3">
                                <ShieldCheck className="h-5 w-5 text-cyan-400" />

                                <h2 className="text-lg font-semibold text-white">
                                    Assessment Workflow
                                </h2>
                            </div>

                            <div className="space-y-3">
                                {[
                                    "Define authorized scope",
                                    "Select assessment modules",
                                    "Run security assessment",
                                    "Collect evidence",
                                    "Analyze findings and risk",
                                    "Apply remediation",
                                    "Verify fixes",
                                    "Generate reports",
                                ].map((step, index) => (
                                    <div
                                        key={step}
                                        className="flex items-center gap-3 rounded-lg border border-slate-800 bg-slate-950/40 p-3"
                                    >
                                        <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-cyan-400/10 text-xs font-semibold text-cyan-400">
                                            {index + 1}
                                        </span>

                                        <span className="text-sm text-slate-300">
                                            {step}
                                        </span>
                                    </div>
                                ))}
                            </div>
                        </GlassCard>

                        <GlassCard className="p-6">
                            <div className="mb-5 flex items-center gap-3">
                                <CircleHelp className="h-5 w-5 text-cyan-400" />

                                <h2 className="text-lg font-semibold text-white">
                                    Frequently Asked Questions
                                </h2>
                            </div>

                            <div className="space-y-4">
                                {faqs.map((faq) => (
                                    <div
                                        key={faq.question}
                                        className="rounded-xl border border-slate-800 bg-slate-950/40 p-4"
                                    >
                                        <h3 className="text-sm font-semibold text-white">
                                            {faq.question}
                                        </h3>

                                        <p className="mt-2 text-sm leading-6 text-slate-400">
                                            {faq.answer}
                                        </p>
                                    </div>
                                ))}
                            </div>
                        </GlassCard>
                    </div>

                    <div className="mt-6 rounded-xl border border-amber-400/20 bg-amber-400/5 p-5">
                        <p className="text-sm font-semibold text-amber-300">
                            Authorized Security Testing
                        </p>

                        <p className="mt-1 text-sm leading-6 text-slate-400">
                            Use SurakshaNetra only on systems, applications and networks
                            that you own or have explicit permission to assess.
                        </p>
                    </div>

                    <div className="mt-8 flex justify-center">
                        <Link
                            href="/dashboard"
                            className="rounded-lg border border-slate-700 bg-slate-900 px-5 py-3 text-sm font-medium text-slate-200 transition hover:border-cyan-400/30 hover:text-cyan-300"
                        >
                            Back to Dashboard
                        </Link>
                    </div>
                </div>
            </div>
        </AppShell>
    );
}
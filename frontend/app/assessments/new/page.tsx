"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import {
    AlertTriangle,
    ArrowLeft,
    ArrowRight,
    Check,
    Globe,
    LockKeyhole,
    Network,
    Play,
    Shield,
    Smartphone,
    Wifi,
} from "lucide-react";

import AppShell from "@/components/layout/AppShell";
import GlassCard from "@/components/ui/GlassCard";

const modules = [
    {
        id: "network",
        name: "Network",
        description: "Host discovery, ports and services",
        icon: Network,
        color: "cyan",
    },
    {
        id: "web",
        name: "Web",
        description: "Web application security assessment",
        icon: Globe,
        color: "blue",
    },
    {
        id: "wifi",
        name: "Wi-Fi",
        description: "Wireless network discovery and checks",
        icon: Wifi,
        color: "purple",
    },
    {
        id: "mobile",
        name: "Mobile",
        description: "Android device and app assessment",
        icon: Smartphone,
        color: "emerald",
    },
    {
        id: "vulnerability",
        name: "Vulnerability",
        description: "Vulnerability correlation and risk analysis",
        icon: Shield,
        color: "amber",
    },
];

export default function NewAssessmentPage() {
    const router = useRouter();

    const [step, setStep] = useState(1);

    const [name, setName] = useState("");
    const [target, setTarget] = useState("");
    const [description, setDescription] = useState("");
    const [authorized, setAuthorized] = useState(false);

    const [selectedModules, setSelectedModules] = useState<string[]>([
        "network",
    ]);

    const [error, setError] = useState("");

    const toggleModule = (id: string) => {
        setSelectedModules((current) =>
            current.includes(id)
                ? current.filter((item) => item !== id)
                : [...current, id]
        );
    };

    const nextStep = () => {
        setError("");

        if (step === 1) {
            if (!name.trim()) {
                setError("Please enter an assessment name.");
                return;
            }

            if (!target.trim()) {
                setError("Please enter a target.");
                return;
            }

            if (!authorized) {
                setError(
                    "Please confirm that you are authorized to assess this target."
                );
                return;
            }
        }

        if (step === 2) {
            if (selectedModules.length === 0) {
                setError("Select at least one assessment module.");
                return;
            }
        }

        setStep((current) => Math.min(current + 1, 3));
    };

    const previousStep = () => {
        setError("");
        setStep((current) => Math.max(current - 1, 1));
    };

    const startAssessment = () => {
        if (!authorized) {
            setError("Authorization confirmation is required.");
            return;
        }

        const assessment = {
            name,
            target,
            description,
            modules: selectedModules,
            createdAt: new Date().toISOString(),
        };

        localStorage.setItem(
            "surakshaNetra_current_assessment",
            JSON.stringify(assessment)
        );

        router.push("/assessments/live");
    };

    return (
        <AppShell>
            <div className="page-enter p-6 lg:p-8">
                <div className="mx-auto max-w-5xl">
                    {/* Header */}
                    <div className="mb-8">
                        <div className="mb-2 text-xs font-semibold uppercase tracking-[0.25em] text-cyan-400">
                            Security Operations
                        </div>

                        <h1 className="text-3xl font-bold text-white">
                            New Assessment
                        </h1>

                        <p className="mt-2 text-sm text-slate-400">
                            Configure an authorized security assessment.
                        </p>
                    </div>

                    {/* Stepper */}
                    <div className="mb-8">
                        <div className="flex items-center">
                            {[1, 2, 3].map((item, index) => {
                                const active = step >= item;

                                return (
                                    <div
                                        key={item}
                                        className="flex flex-1 items-center"
                                    >
                                        <div
                                            className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full border text-xs font-semibold ${active
                                                    ? "border-cyan-400 bg-cyan-400/10 text-cyan-300"
                                                    : "border-slate-700 bg-slate-900 text-slate-600"
                                                }`}
                                        >
                                            {step > item ? (
                                                <Check className="h-4 w-4" />
                                            ) : (
                                                item
                                            )}
                                        </div>

                                        <div className="ml-3">
                                            <div
                                                className={`text-xs font-semibold ${active
                                                        ? "text-white"
                                                        : "text-slate-600"
                                                    }`}
                                            >
                                                {item === 1
                                                    ? "Scope"
                                                    : item === 2
                                                        ? "Modules"
                                                        : "Review"}
                                            </div>
                                        </div>

                                        {index < 2 && (
                                            <div
                                                className={`mx-4 h-px flex-1 ${step > item
                                                        ? "bg-cyan-400/40"
                                                        : "bg-slate-800"
                                                    }`}
                                            />
                                        )}
                                    </div>
                                );
                            })}
                        </div>
                    </div>

                    {/* Error */}
                    {error && (
                        <div className="mb-6 flex items-center gap-3 rounded-xl border border-red-400/20 bg-red-400/5 p-4">
                            <AlertTriangle className="h-5 w-5 shrink-0 text-red-400" />

                            <p className="text-sm text-red-300">
                                {error}
                            </p>
                        </div>
                    )}

                    {/* STEP 1 */}
                    {step === 1 && (
                        <GlassCard className="p-6 lg:p-8">
                            <div className="mb-7">
                                <h2 className="text-xl font-semibold text-white">
                                    Define Assessment Scope
                                </h2>

                                <p className="mt-1 text-sm text-slate-500">
                                    Specify the authorized target and assessment details.
                                </p>
                            </div>

                            <div className="space-y-6">
                                <div>
                                    <label className="mb-2 block text-xs font-medium text-slate-300">
                                        Assessment Name
                                    </label>

                                    <input
                                        value={name}
                                        onChange={(e) => setName(e.target.value)}
                                        placeholder="e.g. Internal Network Security Assessment"
                                        className="cyber-input"
                                    />
                                </div>

                                <div>
                                    <label className="mb-2 block text-xs font-medium text-slate-300">
                                        Target
                                    </label>

                                    <input
                                        value={target}
                                        onChange={(e) => setTarget(e.target.value)}
                                        placeholder="IP, hostname or authorized network range"
                                        className="cyber-input font-mono"
                                    />

                                    <p className="mt-2 text-[11px] text-slate-600">
                                        Example: 192.168.109.128 or 192.168.109.0/24
                                    </p>
                                </div>

                                <div>
                                    <label className="mb-2 block text-xs font-medium text-slate-300">
                                        Description
                                    </label>

                                    <textarea
                                        value={description}
                                        onChange={(e) =>
                                            setDescription(e.target.value)
                                        }
                                        placeholder="Describe the purpose of this assessment..."
                                        rows={5}
                                        className="cyber-input resize-none"
                                    />
                                </div>

                                <div className="rounded-xl border border-amber-400/20 bg-amber-400/5 p-5">
                                    <div className="flex gap-3">
                                        <LockKeyhole className="mt-0.5 h-5 w-5 shrink-0 text-amber-400" />

                                        <div>
                                            <h3 className="text-sm font-semibold text-amber-300">
                                                Authorization Required
                                            </h3>

                                            <p className="mt-1 text-xs leading-5 text-slate-400">
                                                Only assess systems, applications and networks
                                                that you own or have explicit permission to test.
                                            </p>

                                            <label className="mt-4 flex cursor-pointer items-start gap-3">
                                                <input
                                                    type="checkbox"
                                                    checked={authorized}
                                                    onChange={(e) =>
                                                        setAuthorized(e.target.checked)
                                                    }
                                                    className="mt-0.5 h-4 w-4 accent-cyan-400"
                                                />

                                                <span className="text-xs text-slate-300">
                                                    I confirm that I have authorization to assess
                                                    this target.
                                                </span>
                                            </label>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </GlassCard>
                    )}

                    {/* STEP 2 */}
                    {step === 2 && (
                        <GlassCard className="p-6 lg:p-8">
                            <div className="mb-7">
                                <h2 className="text-xl font-semibold text-white">
                                    Select Assessment Modules
                                </h2>

                                <p className="mt-1 text-sm text-slate-500">
                                    Choose the security domains to include.
                                </p>
                            </div>

                            <div className="grid gap-4 md:grid-cols-2">
                                {modules.map((module) => {
                                    const Icon = module.icon;
                                    const selected = selectedModules.includes(
                                        module.id
                                    );

                                    return (
                                        <button
                                            key={module.id}
                                            type="button"
                                            onClick={() => toggleModule(module.id)}
                                            className={`relative rounded-xl border p-5 text-left transition ${selected
                                                    ? "border-cyan-400/40 bg-cyan-400/[0.06] shadow-[0_0_25px_rgba(34,211,238,0.05)]"
                                                    : "border-slate-800 bg-slate-950/30 hover:border-slate-700"
                                                }`}
                                        >
                                            <div className="flex items-start justify-between">
                                                <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-cyan-400/20 bg-cyan-400/10">
                                                    <Icon className="h-5 w-5 text-cyan-400" />
                                                </div>

                                                <div
                                                    className={`flex h-6 w-6 items-center justify-center rounded-full border ${selected
                                                            ? "border-cyan-400 bg-cyan-400 text-slate-950"
                                                            : "border-slate-700"
                                                        }`}
                                                >
                                                    {selected && (
                                                        <Check className="h-3.5 w-3.5" />
                                                    )}
                                                </div>
                                            </div>

                                            <h3 className="mt-5 font-semibold text-white">
                                                {module.name}
                                            </h3>

                                            <p className="mt-2 text-xs leading-5 text-slate-500">
                                                {module.description}
                                            </p>
                                        </button>
                                    );
                                })}
                            </div>

                            <div className="mt-6 rounded-xl border border-slate-800 bg-slate-950/40 p-4">
                                <div className="text-xs text-slate-500">
                                    Selected modules
                                </div>

                                <div className="mt-2 text-lg font-semibold text-white">
                                    {selectedModules.length}
                                </div>
                            </div>
                        </GlassCard>
                    )}

                    {/* STEP 3 */}
                    {step === 3 && (
                        <GlassCard className="p-6 lg:p-8">
                            <div className="mb-7">
                                <h2 className="text-xl font-semibold text-white">
                                    Review Assessment
                                </h2>

                                <p className="mt-1 text-sm text-slate-500">
                                    Verify the configuration before starting.
                                </p>
                            </div>

                            <div className="space-y-4">
                                <div className="rounded-xl border border-slate-800 bg-slate-950/40 p-5">
                                    <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-600">
                                        Assessment
                                    </div>

                                    <div className="mt-2 text-lg font-semibold text-white">
                                        {name}
                                    </div>
                                </div>

                                <div className="grid gap-4 md:grid-cols-2">
                                    <div className="rounded-xl border border-slate-800 bg-slate-950/40 p-5">
                                        <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-600">
                                            Target
                                        </div>

                                        <div className="mt-2 font-mono text-sm text-cyan-300">
                                            {target}
                                        </div>
                                    </div>

                                    <div className="rounded-xl border border-slate-800 bg-slate-950/40 p-5">
                                        <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-600">
                                            Modules
                                        </div>

                                        <div className="mt-2 text-sm text-white">
                                            {selectedModules.length} selected
                                        </div>
                                    </div>
                                </div>

                                {description && (
                                    <div className="rounded-xl border border-slate-800 bg-slate-950/40 p-5">
                                        <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-600">
                                            Description
                                        </div>

                                        <p className="mt-2 text-sm leading-6 text-slate-400">
                                            {description}
                                        </p>
                                    </div>
                                )}

                                <div>
                                    <div className="mb-2 text-[10px] font-semibold uppercase tracking-wider text-slate-600">
                                        Selected Modules
                                    </div>

                                    <div className="flex flex-wrap gap-2">
                                        {selectedModules.map((id) => {
                                            const module = modules.find(
                                                (item) => item.id === id
                                            );

                                            return (
                                                <span
                                                    key={id}
                                                    className="rounded-lg border border-cyan-400/20 bg-cyan-400/5 px-3 py-2 text-xs text-cyan-300"
                                                >
                                                    {module?.name}
                                                </span>
                                            );
                                        })}
                                    </div>
                                </div>

                                <div className="rounded-xl border border-emerald-400/20 bg-emerald-400/5 p-4">
                                    <div className="flex items-center gap-2">
                                        <Check className="h-4 w-4 text-emerald-400" />

                                        <span className="text-xs font-medium text-emerald-300">
                                            Authorization confirmed
                                        </span>
                                    </div>
                                </div>
                            </div>
                        </GlassCard>
                    )}

                    {/* Navigation */}
                    <div className="mt-6 flex items-center justify-between">
                        <button
                            type="button"
                            onClick={previousStep}
                            disabled={step === 1}
                            className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-900 px-4 py-2.5 text-xs font-medium text-slate-300 transition hover:text-white disabled:cursor-not-allowed disabled:opacity-30"
                        >
                            <ArrowLeft className="h-4 w-4" />
                            Back
                        </button>

                        {step < 3 ? (
                            <button
                                type="button"
                                onClick={nextStep}
                                className="cyber-button inline-flex items-center gap-2 rounded-lg bg-gradient-to-r from-cyan-500 to-blue-600 px-5 py-2.5 text-xs font-semibold text-white"
                            >
                                Continue
                                <ArrowRight className="h-4 w-4" />
                            </button>
                        ) : (
                            <button
                                type="button"
                                onClick={startAssessment}
                                className="cyber-button inline-flex items-center gap-2 rounded-lg bg-gradient-to-r from-cyan-500 to-blue-600 px-5 py-2.5 text-xs font-semibold text-white shadow-[0_0_25px_rgba(34,211,238,0.12)]"
                            >
                                <Play className="h-4 w-4" />
                                Start Assessment
                            </button>
                        )}
                    </div>
                </div>
            </div>
        </AppShell>
    );
}
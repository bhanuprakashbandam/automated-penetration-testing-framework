"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import {
    Activity,
    ArrowLeft,
    CheckCircle2,
    Circle,
    Clock3,
    Globe2,
    Network,
    Search,
    Server,
    Shield,
    ShieldAlert,
    Smartphone,
    Terminal,
    Wifi,
} from "lucide-react";

type AssessmentEvent = {
    type?: string;
    event_type?: string;
    assessment_id?: string;
    module?: string;
    status?: string;
    progress?: number;
    message?: string;
    timestamp?: string;
    data?: Record<string, any>;
};

const modules = [
    {
        id: "network_recon",
        name: "Network Discovery",
        icon: Network,
    },
    {
        id: "web_assessment",
        name: "Web Assessment",
        icon: Globe2,
    },
    {
        id: "wifi_assessment",
        name: "Wi-Fi Assessment",
        icon: Wifi,
    },
    {
        id: "mobile_assessment",
        name: "Mobile Assessment",
        icon: Smartphone,
    },
    {
        id: "vulnerability_assessment",
        name: "Vulnerability Analysis",
        icon: ShieldAlert,
    },
];

export default function LiveAssessmentPage() {
    const [assessment, setAssessment] = useState<any>(null);

    const [progress, setProgress] = useState(0);
    const [currentModule, setCurrentModule] = useState("");
    const [status, setStatus] = useState("CONNECTING");

    const [elapsed, setElapsed] = useState(0);

    const [events, setEvents] = useState<AssessmentEvent[]>([]);

    const [assets, setAssets] = useState(0);
    const [findings, setFindings] = useState(0);
    const [evidence, setEvidence] = useState(0);
    const [remediations, setRemediations] = useState(0);

    useEffect(() => {
        const stored = localStorage.getItem(
            "surakshaNetra_current_assessment"
        );

        if (!stored) {
            setStatus("NO_ASSESSMENT");
            return;
        }

        try {
            setAssessment(JSON.parse(stored));
        } catch {
            setStatus("ERROR");
        }
    }, []);

    useEffect(() => {
        if (!assessment?.id) {
            return;
        }

        const startTime = Date.now();

        const clock = setInterval(() => {
            setElapsed(Math.floor((Date.now() - startTime) / 1000));
        }, 1000);

        const websocketUrl =
            `ws://127.0.0.1:8000/ws/assessments/${assessment.id}`;

        console.log("Connecting to:", websocketUrl);

        const websocket = new WebSocket(websocketUrl);

        websocket.onopen = () => {
            console.log("WebSocket connected");
            setStatus("RUNNING");
        };

        websocket.onmessage = (message) => {
            try {
                const event: AssessmentEvent = JSON.parse(message.data);

                console.log("Assessment event:", event);

                setEvents((current) => [
                    ...current.slice(-49),
                    event,
                ]);

                const eventType = event.type || event.event_type;

                if (event.progress !== undefined) {
                    setProgress(event.progress);
                }

                if (event.module) {
                    setCurrentModule(event.module);
                }

                if (event.status) {
                    setStatus(event.status);
                }

                if (eventType === "assessment_started") {
                    setStatus(event.status || "RUNNING");
                }

                if (eventType === "evidence_created") {
                    setEvidence((value) => value + 1);
                }

                if (eventType === "finding_created") {
                    setFindings((value) => value + 1);
                }

                if (eventType === "remediation_created") {
                    setRemediations((value) => value + 1);
                }

                if (eventType === "module_completed") {
                    const data = event.data || {};

                    if (typeof data.assets === "number") {
                        setAssets(data.assets);
                    }

                    if (typeof data.findings === "number") {
                        setFindings(data.findings);
                    }

                    if (typeof data.evidence === "number") {
                        setEvidence(data.evidence);
                    }
                }

                if (eventType === "assessment_completed") {
                    const data = event.data || {};

                    setProgress(100);
                    setStatus("COMPLETED");

                    if (typeof data.assets === "number") {
                        setAssets(data.assets);
                    }

                    if (typeof data.findings === "number") {
                        setFindings(data.findings);
                    }

                    if (typeof data.evidence === "number") {
                        setEvidence(data.evidence);
                    }

                    if (typeof data.remediations === "number") {
                        setRemediations(data.remediations);
                    }
                }
            } catch (error) {
                console.error(
                    "Invalid WebSocket message:",
                    error
                );
            }
        };

        websocket.onerror = (error) => {
            console.error("WebSocket error:", error);
            setStatus("ERROR");
        };

        websocket.onclose = () => {
            console.log("WebSocket disconnected");
        };

        return () => {
            clearInterval(clock);
            websocket.close();
        };
    }, [assessment]);

    const minutes = Math.floor(elapsed / 60)
        .toString()
        .padStart(2, "0");

    const seconds = (elapsed % 60)
        .toString()
        .padStart(2, "0");

    const isComplete =
        status === "COMPLETED" || progress >= 100;

    const getModuleName = (moduleId: string) => {
        return (
            modules.find((module) => module.id === moduleId)?.name ||
            moduleId
        );
    };

    const getModuleStatus = (moduleId: string) => {
        const moduleEvents = events.filter(
            (event) => event.module === moduleId
        );

        const completed = moduleEvents.some(
            (event) =>
                event.type === "module_completed" ||
                event.event_type === "module_completed"
        );

        const running = moduleEvents.some(
            (event) =>
                event.type === "module_started" ||
                event.event_type === "module_started"
        );

        if (completed) {
            return "completed";
        }

        if (running) {
            return "running";
        }

        return "waiting";
    };

    if (status === "NO_ASSESSMENT") {
        return (
            <main className="flex min-h-screen items-center justify-center bg-[#030712] text-white">
                <div className="text-center">
                    <ShieldAlert className="mx-auto mb-4 h-12 w-12 text-red-400" />

                    <h1 className="text-xl font-bold">
                        No Active Assessment
                    </h1>

                    <p className="mt-2 text-sm text-slate-500">
                        Create an assessment before opening this page.
                    </p>

                    <Link
                        href="/assessments/new"
                        className="mt-6 inline-block rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 px-5 py-3 text-sm font-semibold"
                    >
                        Create Assessment
                    </Link>
                </div>
            </main>
        );
    }

    return (
        <main className="min-h-screen bg-[#030712] text-white">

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
                            Live Assessment
                        </h1>
                    </div>
                </div>

                <div className="flex items-center gap-3">

                    <div className="hidden items-center gap-2 rounded-full border border-cyan-400/20 bg-cyan-400/5 px-3 py-2 text-xs text-cyan-400 md:flex">

                        <span className="h-2 w-2 animate-pulse rounded-full bg-cyan-400" />

                        {isComplete
                            ? "Assessment Complete"
                            : status === "ERROR"
                                ? "Connection Error"
                                : "Assessment Running"}

                    </div>

                    <div className="flex h-10 w-10 items-center justify-center rounded-full border border-white/10 bg-white/[0.03]">
                        <Shield
                            size={18}
                            className="text-cyan-400"
                        />
                    </div>

                </div>

            </header>

            <div className="mx-auto max-w-7xl space-y-6 p-6 lg:p-8">

                {/* Assessment Info */}

                <section className="rounded-2xl border border-white/10 bg-white/[0.035] p-6">

                    <div className="flex flex-col justify-between gap-5 lg:flex-row lg:items-center">

                        <div>

                            <p className="text-xs uppercase tracking-widest text-cyan-400">
                                Active Assessment
                            </p>

                            <h2 className="mt-2 text-2xl font-bold">
                                {assessment?.name ||
                                    "Security Assessment"}
                            </h2>

                            <div className="mt-3 flex flex-wrap gap-4 text-xs text-slate-500">

                                <span className="flex items-center gap-2">
                                    <Server size={14} />
                                    {assessment?.target}
                                </span>

                                <span className="flex items-center gap-2">
                                    <Clock3 size={14} />
                                    {minutes}:{seconds}
                                </span>

                                <span className="flex items-center gap-2">
                                    <Terminal size={14} />
                                    {assessment?.id}
                                </span>

                            </div>

                        </div>

                        <div className="text-right">

                            <p className="text-3xl font-bold text-cyan-400">
                                {progress}%
                            </p>

                            <p className="text-xs text-slate-600">
                                Overall Progress
                            </p>

                        </div>

                    </div>

                    <div className="mt-7">

                        <div className="h-2 overflow-hidden rounded-full bg-white/5">

                            <motion.div
                                className="h-full rounded-full bg-gradient-to-r from-cyan-400 via-blue-500 to-purple-500"
                                animate={{
                                    width: `${progress}%`,
                                }}
                                transition={{
                                    duration: 0.2,
                                }}
                            />

                        </div>

                    </div>

                </section>

                <div className="grid gap-6 xl:grid-cols-[1.5fr_1fr]">

                    {/* Modules */}

                    <section className="rounded-2xl border border-white/10 bg-white/[0.035] p-6">

                        <div className="mb-6 flex items-center justify-between">

                            <div>
                                <p className="text-xs uppercase tracking-widest text-cyan-400">
                                    Execution Pipeline
                                </p>

                                <h3 className="mt-1 text-xl font-bold">
                                    Security Modules
                                </h3>
                            </div>

                            <Activity
                                size={20}
                                className="animate-pulse text-cyan-400"
                            />

                        </div>

                        <div className="space-y-3">

                            {modules.map((module) => {

                                const Icon = module.icon;

                                const moduleStatus =
                                    getModuleStatus(
                                        module.id
                                    );

                                return (
                                    <ModuleRow
                                        key={module.id}
                                        icon={<Icon size={19} />}
                                        name={module.name}
                                        status={moduleStatus}
                                    />
                                );
                            })}

                        </div>

                        <div className="mt-6 grid grid-cols-4 gap-3">

                            <Metric
                                icon={<Server size={17} />}
                                value={assets.toString()}
                                label="Assets"
                            />

                            <Metric
                                icon={<Network size={17} />}
                                value={evidence.toString()}
                                label="Evidence"
                            />

                            <Metric
                                icon={<ShieldAlert size={17} />}
                                value={findings.toString()}
                                label="Findings"
                            />

                            <Metric
                                icon={<Shield size={17} />}
                                value={remediations.toString()}
                                label="Remediations"
                            />

                        </div>

                    </section>

                    {/* Live Events */}

                    <section className="rounded-2xl border border-white/10 bg-[#02050b] p-6">

                        <div className="mb-5 flex items-center justify-between">

                            <div>
                                <p className="text-xs uppercase tracking-widest text-cyan-400">
                                    Live Stream
                                </p>

                                <h3 className="mt-1 text-xl font-bold">
                                    Assessment Activity
                                </h3>
                            </div>

                            <div className="flex items-center gap-2 text-xs text-emerald-400">

                                <span className="h-2 w-2 animate-pulse rounded-full bg-emerald-400" />

                                Live

                            </div>

                        </div>

                        <div className="h-[350px] overflow-y-auto rounded-xl border border-white/5 bg-black/30 p-4">

                            <div className="space-y-3 font-mono text-xs">

                                {events.map((event, index) => {

                                    const eventType =
                                        event.type ||
                                        event.event_type ||
                                        "event";

                                    return (
                                        <motion.div
                                            key={`${event.timestamp}-${index}`}
                                            initial={{
                                                opacity: 0,
                                                x: -10,
                                            }}
                                            animate={{
                                                opacity: 1,
                                                x: 0,
                                            }}
                                            className="flex gap-3"
                                        >

                                            <span className="text-slate-700">
                                                [
                                                {String(
                                                    index + 1
                                                ).padStart(
                                                    2,
                                                    "0"
                                                )}
                                                ]
                                            </span>

                                            <span className="text-cyan-400">
                                                {eventType}
                                            </span>

                                            <span className="text-slate-500">
                                                {event.message ||
                                                    event.module ||
                                                    ""}
                                            </span>

                                        </motion.div>
                                    );
                                })}

                                {!isComplete && (
                                    <div className="flex items-center gap-2 text-cyan-400">
                                        <span className="animate-pulse">
                                            ▊
                                        </span>
                                        processing...
                                    </div>
                                )}

                            </div>

                        </div>

                    </section>

                </div>

                {/* Current Operation */}

                <section className="rounded-2xl border border-white/10 bg-white/[0.035] p-6">

                    <div className="flex flex-col gap-6 lg:flex-row lg:items-center">

                        <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-cyan-400/10 text-cyan-400">

                            {isComplete ? (
                                <CheckCircle2 size={28} />
                            ) : (
                                <Search
                                    size={28}
                                    className="animate-pulse"
                                />
                            )}

                        </div>

                        <div className="flex-1">

                            <p className="text-xs uppercase tracking-widest text-cyan-400">
                                Current Operation
                            </p>

                            <h3 className="mt-1 text-lg font-bold">

                                {isComplete
                                    ? "Assessment completed successfully"
                                    : currentModule
                                        ? getModuleName(
                                            currentModule
                                        )
                                        : "Initializing assessment..."}

                            </h3>

                            <p className="mt-1 text-sm text-slate-500">

                                {isComplete
                                    ? "Evidence and findings are ready for analysis."
                                    : "Analyzing authorized target and collecting security evidence..."}

                            </p>

                        </div>

                        {!isComplete && (
                            <div className="flex items-center gap-3 text-sm text-slate-500">
                                <span className="h-2 w-2 animate-pulse rounded-full bg-cyan-400" />
                                Processing
                            </div>
                        )}

                    </div>

                </section>

                {/* Findings */}

                <section>

                    <div className="mb-4">

                        <p className="text-xs uppercase tracking-widest text-cyan-400">
                            Live Findings
                        </p>

                        <h3 className="mt-1 text-xl font-bold">
                            Findings Detected
                        </h3>

                    </div>

                    <div className="grid gap-4 md:grid-cols-3">

                        <FindingCard
                            severity="Findings"
                            count={findings.toString()}
                            description="Security findings detected during assessment"
                            type="critical"
                        />

                        <FindingCard
                            severity="Evidence"
                            count={evidence.toString()}
                            description="Observable evidence collected"
                            type="high"
                        />

                        <FindingCard
                            severity="Remediation"
                            count={remediations.toString()}
                            description="Recommended remediation actions"
                            type="medium"
                        />

                    </div>

                </section>

                {/* Bottom */}

                <div className="flex flex-col justify-between gap-4 border-t border-white/10 pt-6 sm:flex-row sm:items-center">

                    <div className="flex items-center gap-2 text-xs text-slate-600">

                        <Shield size={14} />

                        Authorized assessment only

                    </div>

                    {isComplete ? (
                        <Link
                            href="/assessments/results"
                            className="flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 px-6 py-3 text-sm font-semibold"
                        >
                            View Results

                            <ArrowLeft
                                size={17}
                                className="rotate-180"
                            />

                        </Link>
                    ) : (
                        <button
                            disabled
                            className="rounded-xl border border-white/10 px-6 py-3 text-sm text-slate-600"
                        >
                            Assessment Running...
                        </button>
                    )}

                </div>

            </div>

        </main>
    );
}

function ModuleRow({
    icon,
    name,
    status,
}: {
    icon: React.ReactNode;
    name: string;
    status: string;
}) {
    const completed = status === "completed";
    const running = status === "running";

    return (
        <div
            className={`flex items-center gap-4 rounded-xl border p-4 transition ${
                running
                    ? "border-cyan-400/30 bg-cyan-400/[0.05]"
                    : "border-white/5 bg-white/[0.02]"
            }`}
        >

            <div
                className={`flex h-10 w-10 items-center justify-center rounded-xl ${
                    completed
                        ? "bg-emerald-400/10 text-emerald-400"
                        : running
                            ? "bg-cyan-400/10 text-cyan-400"
                            : "bg-white/[0.04] text-slate-600"
                }`}
            >
                {completed ? (
                    <CheckCircle2 size={19} />
                ) : (
                    icon
                )}
            </div>

            <div className="flex-1">

                <p
                    className={`text-sm font-medium ${
                        running
                            ? "text-cyan-400"
                            : "text-slate-300"
                    }`}
                >
                    {name}
                </p>

                <p className="mt-1 text-xs text-slate-600">

                    {completed
                        ? "Completed"
                        : running
                            ? "Currently processing"
                            : "Waiting"}

                </p>

            </div>

            <div>

                {completed ? (
                    <CheckCircle2
                        size={17}
                        className="text-emerald-400"
                    />
                ) : running ? (
                    <Activity
                        size={17}
                        className="animate-pulse text-cyan-400"
                    />
                ) : (
                    <Circle
                        size={17}
                        className="text-slate-700"
                    />
                )}

            </div>

        </div>
    );
}

function Metric({
    icon,
    value,
    label,
}: {
    icon: React.ReactNode;
    value: string;
    label: string;
}) {
    return (
        <div className="rounded-xl border border-white/5 bg-black/20 p-4">

            <div className="flex items-center gap-2 text-cyan-400">

                {icon}

                <span className="text-lg font-bold">
                    {value}
                </span>

            </div>

            <p className="mt-1 text-xs text-slate-600">
                {label}
            </p>

        </div>
    );
}

function FindingCard({
    severity,
    count,
    description,
    type,
}: {
    severity: string;
    count: string;
    description: string;
    type: "critical" | "high" | "medium";
}) {
    const styles = {
        critical:
            "border-red-400/20 bg-red-400/[0.04] text-red-400",
        high:
            "border-orange-400/20 bg-orange-400/[0.04] text-orange-400",
        medium:
            "border-yellow-400/20 bg-yellow-400/[0.04] text-yellow-400",
    };

    return (
        <div
            className={`rounded-2xl border p-5 ${styles[type]}`}
        >

            <div className="flex items-center justify-between">

                <p className="text-sm font-semibold">
                    {severity}
                </p>

                <ShieldAlert size={19} />

            </div>

            <p className="mt-4 text-3xl font-bold">
                {count}
            </p>

            <p className="mt-2 text-xs text-slate-500">
                {description}
            </p>

        </div>
    );
}
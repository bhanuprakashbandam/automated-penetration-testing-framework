"use client";

import {
    Bell,
    CheckCircle2,
    Database,
    KeyRound,
    Monitor,
    Save,
    Settings as SettingsIcon,
    Shield,
    SlidersHorizontal,
    UserRound,
} from "lucide-react";
import { useState } from "react";
import AppShell from "@/components/layout/AppShell";
import GlassCard from "@/components/ui/GlassCard";
import PageHeader from "@/components/ui/PageHeader";

export default function SettingsPage() {
    const [notifications, setNotifications] = useState(true);
    const [assessmentAlerts, setAssessmentAlerts] = useState(true);
    const [findingAlerts, setFindingAlerts] = useState(true);
    const [autoSave, setAutoSave] = useState(true);
    const [darkMode, setDarkMode] = useState(true);
    const [saved, setSaved] = useState(false);

    const saveSettings = () => {
        setSaved(true);

        setTimeout(() => {
            setSaved(false);
        }, 2000);
    };

    return (
        <AppShell>
            <div className="page-enter min-h-screen px-4 py-6 sm:px-6 lg:px-8">
                <PageHeader
                    title="Settings"
                    description="Configure your SurakshaNetra security platform preferences."
                    icon={SettingsIcon}
                />

                <div className="mt-6 grid gap-6 xl:grid-cols-[240px_1fr]">
                    {/* Settings Navigation */}
                    <GlassCard className="h-fit">
                        <nav className="space-y-1">
                            <SettingsNav
                                icon={SlidersHorizontal}
                                label="General"
                                active
                            />

                            <SettingsNav
                                icon={Bell}
                                label="Notifications"
                            />

                            <SettingsNav
                                icon={Shield}
                                label="Security"
                            />

                            <SettingsNav
                                icon={Database}
                                label="Data & Storage"
                            />

                            <SettingsNav
                                icon={Monitor}
                                label="Appearance"
                            />

                            <SettingsNav
                                icon={UserRound}
                                label="Account"
                            />
                        </nav>
                    </GlassCard>

                    {/* Settings Content */}
                    <div className="space-y-6">
                        {/* General */}
                        <GlassCard>
                            <div className="flex items-center gap-3 border-b border-white/10 pb-5">
                                <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-cyan-400/20 bg-cyan-400/10">
                                    <SlidersHorizontal
                                        size={19}
                                        className="text-cyan-400"
                                    />
                                </div>

                                <div>
                                    <h2 className="font-semibold text-white">
                                        General Settings
                                    </h2>

                                    <p className="mt-1 text-xs text-slate-500">
                                        Basic platform behavior and assessment preferences.
                                    </p>
                                </div>
                            </div>

                            <div className="mt-6 space-y-5">
                                <SettingRow
                                    title="Automatic Save"
                                    description="Automatically save assessment progress and configuration."
                                    enabled={autoSave}
                                    onChange={setAutoSave}
                                />

                                <SettingRow
                                    title="Dark Mode"
                                    description="Use the dark cybersecurity interface across the platform."
                                    enabled={darkMode}
                                    onChange={setDarkMode}
                                />
                            </div>
                        </GlassCard>

                        {/* Notifications */}
                        <GlassCard>
                            <div className="flex items-center gap-3 border-b border-white/10 pb-5">
                                <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-purple-400/20 bg-purple-400/10">
                                    <Bell
                                        size={19}
                                        className="text-purple-400"
                                    />
                                </div>

                                <div>
                                    <h2 className="font-semibold text-white">
                                        Notifications
                                    </h2>

                                    <p className="mt-1 text-xs text-slate-500">
                                        Control security events and assessment notifications.
                                    </p>
                                </div>
                            </div>

                            <div className="mt-6 space-y-5">
                                <SettingRow
                                    title="Enable Notifications"
                                    description="Receive platform notifications for important security events."
                                    enabled={notifications}
                                    onChange={setNotifications}
                                />

                                <SettingRow
                                    title="Assessment Alerts"
                                    description="Notify when an assessment starts, completes, or fails."
                                    enabled={assessmentAlerts}
                                    onChange={setAssessmentAlerts}
                                />

                                <SettingRow
                                    title="Finding Alerts"
                                    description="Notify when new critical or high-priority findings are detected."
                                    enabled={findingAlerts}
                                    onChange={setFindingAlerts}
                                />
                            </div>
                        </GlassCard>

                        {/* Security */}
                        <GlassCard>
                            <div className="flex items-center gap-3 border-b border-white/10 pb-5">
                                <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-emerald-400/20 bg-emerald-400/10">
                                    <Shield
                                        size={19}
                                        className="text-emerald-400"
                                    />
                                </div>

                                <div>
                                    <h2 className="font-semibold text-white">
                                        Security
                                    </h2>

                                    <p className="mt-1 text-xs text-slate-500">
                                        Account and assessment security configuration.
                                    </p>
                                </div>
                            </div>

                            <div className="mt-6 space-y-3">
                                <button className="flex w-full items-center justify-between rounded-xl border border-white/10 bg-white/[0.025] p-4 text-left transition hover:border-cyan-400/20">
                                    <div className="flex items-center gap-3">
                                        <KeyRound
                                            size={18}
                                            className="text-cyan-400"
                                        />

                                        <div>
                                            <p className="text-sm font-medium text-white">
                                                Change Password
                                            </p>

                                            <p className="mt-1 text-xs text-slate-500">
                                                Update your account password.
                                            </p>
                                        </div>
                                    </div>

                                    <span className="text-xs text-cyan-400">
                                        Change
                                    </span>
                                </button>

                                <div className="rounded-xl border border-emerald-400/10 bg-emerald-400/[0.03] p-4">
                                    <div className="flex items-center gap-3">
                                        <CheckCircle2
                                            size={18}
                                            className="text-emerald-400"
                                        />

                                        <div>
                                            <p className="text-sm font-medium text-white">
                                                Security Engine
                                            </p>

                                            <p className="mt-1 text-xs text-emerald-400">
                                                Online and ready
                                            </p>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </GlassCard>

                        {/* Engine */}
                        <GlassCard>
                            <div className="flex items-center gap-3 border-b border-white/10 pb-5">
                                <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-blue-400/20 bg-blue-400/10">
                                    <Database
                                        size={19}
                                        className="text-blue-400"
                                    />
                                </div>

                                <div>
                                    <h2 className="font-semibold text-white">
                                        Assessment Engine
                                    </h2>

                                    <p className="mt-1 text-xs text-slate-500">
                                        Current engine configuration.
                                    </p>
                                </div>
                            </div>

                            <div className="mt-6 grid gap-4 sm:grid-cols-2">
                                <ConfigItem
                                    label="Engine"
                                    value="SurakshaNetra Core"
                                />

                                <ConfigItem
                                    label="Backend"
                                    value="FastAPI"
                                />

                                <ConfigItem
                                    label="Database"
                                    value="SQLite"
                                />

                                <ConfigItem
                                    label="Runtime"
                                    value="Python 3.11+"
                                />

                                <ConfigItem
                                    label="Frontend"
                                    value="Next.js"
                                />

                                <ConfigItem
                                    label="Communication"
                                    value="REST + WebSocket"
                                />
                            </div>
                        </GlassCard>

                        {/* Save */}
                        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-end">
                            {saved && (
                                <div className="flex items-center gap-2 text-sm text-emerald-400">
                                    <CheckCircle2 size={17} />
                                    Settings saved
                                </div>
                            )}

                            <button
                                onClick={saveSettings}
                                className="cyber-button flex items-center justify-center gap-2 rounded-lg bg-cyan-400 px-5 py-3 text-sm font-semibold text-slate-950"
                            >
                                <Save size={17} />
                                Save Settings
                            </button>
                        </div>

                        {/* Notice */}
                        <div className="rounded-xl border border-yellow-400/10 bg-yellow-400/[0.03] p-4">
                            <p className="text-xs leading-6 text-slate-400">
                                These settings currently control the frontend
                                demonstration interface. Persistent account,
                                notification, and engine configuration will be
                                connected to the FastAPI backend later.
                            </p>
                        </div>
                    </div>
                </div>
            </div>
        </AppShell>
    );
}

function SettingsNav({
    icon: Icon,
    label,
    active = false,
}: {
    icon: React.ElementType;
    label: string;
    active?: boolean;
}) {
    return (
        <button
            className={`flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-left text-sm transition ${active
                    ? "border border-cyan-400/20 bg-cyan-400/10 text-cyan-300"
                    : "text-slate-500 hover:bg-white/5 hover:text-white"
                }`}
        >
            <Icon size={17} />
            {label}
        </button>
    );
}

function SettingRow({
    title,
    description,
    enabled,
    onChange,
}: {
    title: string;
    description: string;
    enabled: boolean;
    onChange: (value: boolean) => void;
}) {
    return (
        <div className="flex items-center justify-between gap-5 rounded-xl border border-white/10 bg-white/[0.02] p-4">
            <div>
                <p className="text-sm font-medium text-white">
                    {title}
                </p>

                <p className="mt-1 max-w-xl text-xs leading-5 text-slate-500">
                    {description}
                </p>
            </div>

            <button
                onClick={() => onChange(!enabled)}
                aria-label={`Toggle ${title}`}
                className={`relative h-6 w-11 shrink-0 rounded-full transition ${enabled ? "bg-cyan-400" : "bg-slate-700"
                    }`}
            >
                <span
                    className={`absolute top-1 h-4 w-4 rounded-full bg-white transition ${enabled ? "left-6" : "left-1"
                        }`}
                />
            </button>
        </div>
    );
}

function ConfigItem({
    label,
    value,
}: {
    label: string;
    value: string;
}) {
    return (
        <div className="rounded-xl border border-white/10 bg-white/[0.025] p-4">
            <p className="text-xs text-slate-500">{label}</p>

            <p className="mt-2 font-mono text-sm text-cyan-300">
                {value}
            </p>
        </div>
    );
}
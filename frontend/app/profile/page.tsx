"use client";

import {
    Activity,
    Camera,
    CheckCircle2,
    LockKeyhole,
    Mail,
    Save,
    Shield,
    User,
} from "lucide-react";
import { useState } from "react";
import AppShell from "@/components/layout/AppShell";
import GlassCard from "@/components/ui/GlassCard";
import PageHeader from "@/components/ui/PageHeader";

export default function ProfilePage() {
    const [name, setName] = useState("Bhanu Prakash");
    const [email, setEmail] = useState("bhanu@example.com");
    const [saved, setSaved] = useState(false);

    const saveProfile = () => {
        setSaved(true);

        setTimeout(() => {
            setSaved(false);
        }, 2000);
    };

    return (
        <AppShell>
            <div className="page-enter min-h-screen px-4 py-6 sm:px-6 lg:px-8">
                <PageHeader
                    title="Profile"
                    description="Manage your SurakshaNetra account information and security status."
                    icon={User}
                />

                <div className="mt-6 grid gap-6 xl:grid-cols-[320px_1fr]">
                    {/* Profile Card */}
                    <GlassCard className="h-fit">
                        <div className="flex flex-col items-center text-center">
                            <div className="relative">
                                <div className="flex h-28 w-28 items-center justify-center rounded-full border border-cyan-400/30 bg-gradient-to-br from-cyan-400/20 via-blue-500/20 to-purple-500/20 text-3xl font-bold text-cyan-300 shadow-[0_0_40px_rgba(34,211,238,0.12)]">
                                    BP
                                </div>

                                <button
                                    className="absolute bottom-0 right-0 flex h-9 w-9 items-center justify-center rounded-full border border-white/10 bg-slate-900 text-slate-300 transition hover:border-cyan-400/30 hover:text-cyan-300"
                                    aria-label="Change profile photo"
                                >
                                    <Camera size={16} />
                                </button>
                            </div>

                            <h2 className="mt-5 text-xl font-bold text-white">
                                {name}
                            </h2>

                            <p className="mt-1 text-sm text-slate-500">
                                Security Analyst
                            </p>

                            <div className="mt-4 flex items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/10 px-3 py-1.5 text-xs text-emerald-400">
                                <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
                                Account Active
                            </div>
                        </div>

                        <div className="mt-7 space-y-3 border-t border-white/10 pt-6">
                            <ProfileInfo
                                icon={Mail}
                                label="Email"
                                value={email}
                            />

                            <ProfileInfo
                                icon={Shield}
                                label="Role"
                                value="Security Analyst"
                            />

                            <ProfileInfo
                                icon={Activity}
                                label="Assessments"
                                value="24 completed"
                            />
                        </div>
                    </GlassCard>

                    {/* Main Content */}
                    <div className="space-y-6">
                        {/* Account Information */}
                        <GlassCard>
                            <div className="flex items-center gap-3 border-b border-white/10 pb-5">
                                <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-cyan-400/20 bg-cyan-400/10">
                                    <User
                                        size={19}
                                        className="text-cyan-400"
                                    />
                                </div>

                                <div>
                                    <h2 className="font-semibold text-white">
                                        Account Information
                                    </h2>

                                    <p className="mt-1 text-xs text-slate-500">
                                        Update your basic profile information.
                                    </p>
                                </div>
                            </div>

                            <div className="mt-6 grid gap-5 md:grid-cols-2">
                                <div>
                                    <label className="mb-2 block text-xs font-medium text-slate-400">
                                        Full Name
                                    </label>

                                    <input
                                        value={name}
                                        onChange={(e) => setName(e.target.value)}
                                        className="cyber-input"
                                        placeholder="Enter your name"
                                    />
                                </div>

                                <div>
                                    <label className="mb-2 block text-xs font-medium text-slate-400">
                                        Email Address
                                    </label>

                                    <input
                                        value={email}
                                        onChange={(e) => setEmail(e.target.value)}
                                        className="cyber-input"
                                        type="email"
                                        placeholder="Enter your email"
                                    />
                                </div>

                                <div>
                                    <label className="mb-2 block text-xs font-medium text-slate-400">
                                        Role
                                    </label>

                                    <input
                                        value="Security Analyst"
                                        disabled
                                        className="cyber-input cursor-not-allowed opacity-60"
                                    />
                                </div>

                                <div>
                                    <label className="mb-2 block text-xs font-medium text-slate-400">
                                        Organization
                                    </label>

                                    <input
                                        value="SurakshaNetra Lab"
                                        disabled
                                        className="cyber-input cursor-not-allowed opacity-60"
                                    />
                                </div>
                            </div>
                        </GlassCard>

                        {/* Account Security */}
                        <GlassCard>
                            <div className="flex items-center gap-3 border-b border-white/10 pb-5">
                                <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-emerald-400/20 bg-emerald-400/10">
                                    <LockKeyhole
                                        size={19}
                                        className="text-emerald-400"
                                    />
                                </div>

                                <div>
                                    <h2 className="font-semibold text-white">
                                        Account Security
                                    </h2>

                                    <p className="mt-1 text-xs text-slate-500">
                                        Security information for your account.
                                    </p>
                                </div>
                            </div>

                            <div className="mt-6 space-y-3">
                                <SecurityRow
                                    title="Password"
                                    description="Your password is securely protected."
                                    action="Change"
                                />

                                <SecurityRow
                                    title="Two-Factor Authentication"
                                    description="Additional account protection is available."
                                    action="Configure"
                                />

                                <SecurityRow
                                    title="Active Sessions"
                                    description="1 active session on this device."
                                    action="View"
                                />
                            </div>
                        </GlassCard>

                        {/* Activity */}
                        <GlassCard>
                            <div className="flex items-center gap-3 border-b border-white/10 pb-5">
                                <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-purple-400/20 bg-purple-400/10">
                                    <Activity
                                        size={19}
                                        className="text-purple-400"
                                    />
                                </div>

                                <div>
                                    <h2 className="font-semibold text-white">
                                        Account Activity
                                    </h2>

                                    <p className="mt-1 text-xs text-slate-500">
                                        Recent account activity.
                                    </p>
                                </div>
                            </div>

                            <div className="mt-6 space-y-4">
                                <ActivityItem
                                    title="Successful login"
                                    description="Login from current device"
                                    time="Today, 10:24 AM"
                                />

                                <ActivityItem
                                    title="Assessment completed"
                                    description="ASM-C961942D"
                                    time="Today, 10:55 AM"
                                />

                                <ActivityItem
                                    title="Profile accessed"
                                    description="Account profile viewed"
                                    time="Today, 11:02 AM"
                                />
                            </div>
                        </GlassCard>

                        {/* Save */}
                        <div className="flex flex-col items-stretch justify-end gap-3 sm:flex-row sm:items-center">
                            {saved && (
                                <div className="flex items-center justify-center gap-2 text-sm text-emerald-400">
                                    <CheckCircle2 size={17} />
                                    Profile saved
                                </div>
                            )}

                            <button
                                onClick={saveProfile}
                                className="cyber-button flex items-center justify-center gap-2 rounded-lg bg-cyan-400 px-5 py-3 text-sm font-semibold text-slate-950"
                            >
                                <Save size={17} />
                                Save Profile
                            </button>
                        </div>

                        <div className="rounded-xl border border-yellow-400/10 bg-yellow-400/[0.03] p-4">
                            <p className="text-xs leading-6 text-slate-400">
                                Profile changes are currently stored only in the
                                frontend session. Persistent account management will
                                be connected to the FastAPI authentication layer.
                            </p>
                        </div>
                    </div>
                </div>
            </div>
        </AppShell>
    );
}

function ProfileInfo({
    icon: Icon,
    label,
    value,
}: {
    icon: React.ElementType;
    label: string;
    value: string;
}) {
    return (
        <div className="flex items-center gap-3">
            <Icon size={15} className="text-slate-500" />

            <div className="min-w-0">
                <p className="text-[11px] text-slate-600">
                    {label}
                </p>

                <p className="truncate text-xs text-slate-400">
                    {value}
                </p>
            </div>
        </div>
    );
}

function SecurityRow({
    title,
    description,
    action,
}: {
    title: string;
    description: string;
    action: string;
}) {
    return (
        <div className="flex flex-col gap-3 rounded-xl border border-white/10 bg-white/[0.02] p-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
                <p className="text-sm font-medium text-white">
                    {title}
                </p>

                <p className="mt-1 text-xs text-slate-500">
                    {description}
                </p>
            </div>

            <button className="self-start rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-xs text-slate-400 transition hover:border-cyan-400/20 hover:text-cyan-300 sm:self-auto">
                {action}
            </button>
        </div>
    );
}

function ActivityItem({
    title,
    description,
    time,
}: {
    title: string;
    description: string;
    time: string;
}) {
    return (
        <div className="flex gap-3">
            <div className="mt-1 h-2 w-2 shrink-0 rounded-full bg-cyan-400 shadow-[0_0_10px_rgba(34,211,238,0.5)]" />

            <div className="flex-1">
                <div className="flex flex-col justify-between gap-1 sm:flex-row">
                    <p className="text-sm font-medium text-white">
                        {title}
                    </p>

                    <span className="text-[11px] text-slate-600">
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
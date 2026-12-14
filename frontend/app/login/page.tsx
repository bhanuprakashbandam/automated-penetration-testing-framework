"use client";

import { useState } from "react";
import Link from "next/link";
import { Eye, EyeOff, LockKeyhole, Mail, ShieldCheck } from "lucide-react";
import { useRouter } from "next/navigation";

export default function LoginPage() {
    const router = useRouter();

    const [showPassword, setShowPassword] = useState(false);
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [remember, setRemember] = useState(false);

    const handleLogin = (e: React.FormEvent) => {
        e.preventDefault();

        if (!email || !password) {
            alert("Please enter email and password.");
            return;
        }

        router.push("/dashboard");
    };

    return (
        <main className="relative min-h-screen overflow-hidden bg-[#030914] text-white">

            {/* Background */}
            <div className="pointer-events-none absolute inset-0">
                <div className="absolute inset-0 bg-[linear-gradient(rgba(34,211,238,0.035)_1px,transparent_1px),linear-gradient(90deg,rgba(34,211,238,0.035)_1px,transparent_1px)] bg-[size:48px_48px]" />

                <div className="absolute left-[-10%] top-[25%] h-[500px] w-[500px] rounded-full bg-cyan-500/10 blur-[130px]" />

                <div className="absolute right-[-10%] top-[15%] h-[550px] w-[550px] rounded-full bg-blue-600/10 blur-[140px]" />

                <div className="absolute bottom-[-15%] left-[35%] h-[400px] w-[600px] rounded-full bg-purple-600/10 blur-[150px]" />

                <div className="absolute left-[7%] top-[17%] h-2 w-2 animate-pulse rounded-full bg-cyan-400 shadow-[0_0_15px_#22d3ee]" />

                <div className="absolute right-[8%] top-[30%] h-1.5 w-1.5 animate-pulse rounded-full bg-blue-400 shadow-[0_0_15px_#60a5fa]" />

                <div className="absolute bottom-[18%] left-[18%] h-1.5 w-1.5 animate-pulse rounded-full bg-purple-400 shadow-[0_0_15px_#a78bfa]" />
            </div>

            {/* Top navigation */}
            <div className="absolute right-6 top-5 z-20 hidden items-center gap-6 text-xs text-slate-500 md:flex">
                <span className="text-slate-400">DETECT</span>
                <span>|</span>
                <span className="border-b border-cyan-400 pb-2 text-cyan-300">
                    ANALYZE
                </span>
                <span>|</span>
                <span className="text-slate-400">SECURE</span>
            </div>

            <div className="relative z-10 mx-auto flex min-h-screen max-w-7xl items-center px-5 py-12 md:px-10 lg:px-16">

                <div className="grid w-full items-center gap-12 lg:grid-cols-[1.05fr_0.95fr]">

                    {/* LEFT */}
                    <section className="max-w-2xl">

                        {/* Logo */}
                        <div className="mb-10 flex items-center gap-4">
                            <div className="flex h-14 w-14 items-center justify-center rounded-2xl border border-cyan-400/30 bg-cyan-400/10 shadow-[0_0_30px_rgba(34,211,238,0.12)]">
                                <ShieldCheck
                                    size={30}
                                    className="text-cyan-300"
                                />
                            </div>

                            <div>
                                <h1 className="text-2xl font-bold">
                                    Suraksha<span className="text-cyan-400">Netra</span>
                                </h1>

                                <p className="mt-1 text-xs text-slate-500">
                                    Unified Penetration Testing Framework
                                </p>
                            </div>
                        </div>

                        {/* Hero */}
                        <div>
                            <h2 className="max-w-xl text-5xl font-bold leading-[1.08] tracking-tight md:text-6xl">
                                See Your
                                <br />
                                <span className="bg-gradient-to-r from-cyan-400 via-blue-400 to-purple-400 bg-clip-text text-transparent">
                                    Security Clearly.
                                </span>
                            </h2>

                            <p className="mt-7 max-w-xl text-base leading-8 text-slate-400">
                                AI-powered security assessment platform for discovering
                                assets, identifying vulnerabilities, analyzing risk and
                                generating evidence-based security reports.
                            </p>
                        </div>

                        {/* Feature cards */}
                        <div className="mt-10 grid max-w-2xl grid-cols-1 gap-3 sm:grid-cols-3">

                            <FeatureCard
                                icon="◎"
                                title="Discover"
                                subtitle="Assets"
                            />

                            <FeatureCard
                                icon="⌁"
                                title="Analyze"
                                subtitle="Threats"
                            />

                            <FeatureCard
                                icon="◈"
                                title="Protect"
                                subtitle="Systems"
                            />

                        </div>

                        {/* Status */}
                        <div className="mt-10 flex items-center gap-3">
                            <span className="h-2 w-2 animate-pulse rounded-full bg-emerald-400 shadow-[0_0_12px_rgba(52,211,153,0.8)]" />

                            <div>
                                <p className="text-sm text-slate-400">
                                    Security Engine Ready
                                </p>

                                <p className="mt-1 text-xs text-slate-600">
                                    Advanced tools. Real insights. Safer systems.
                                </p>
                            </div>
                        </div>
                    </section>

                    {/* LOGIN CARD */}
                    <section className="mx-auto w-full max-w-md lg:ml-auto">

                        <div className="relative overflow-hidden rounded-3xl border border-white/10 bg-[#0a1422]/90 p-7 shadow-2xl shadow-cyan-950/30 backdrop-blur-2xl md:p-8">

                            {/* Glow */}
                            <div className="pointer-events-none absolute -right-24 -top-24 h-56 w-56 rounded-full bg-cyan-400/10 blur-3xl" />

                            <div className="relative">

                                <p className="text-xs font-medium tracking-wide text-cyan-400">
                                    SECURITY CONSOLE
                                </p>

                                <h2 className="mt-3 text-3xl font-bold">
                                    Welcome Back
                                </h2>

                                <p className="mt-2 text-sm text-slate-500">
                                    Sign in to access your security dashboard.
                                </p>

                                <form
                                    onSubmit={handleLogin}
                                    className="mt-8 space-y-5"
                                >

                                    {/* Email */}
                                    <div>
                                        <label className="mb-2 block text-xs font-medium text-slate-300">
                                            Email Address
                                        </label>

                                        <div className="relative">
                                            <Mail
                                                size={18}
                                                className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500"
                                            />

                                            <input
                                                type="email"
                                                value={email}
                                                onChange={(e) =>
                                                    setEmail(e.target.value)
                                                }
                                                placeholder="Enter your email"
                                                className="h-13 w-full rounded-xl border border-white/10 bg-[#111d2d] px-11 text-sm text-white outline-none transition placeholder:text-slate-600 focus:border-cyan-400/50 focus:ring-2 focus:ring-cyan-400/10"
                                            />
                                        </div>
                                    </div>

                                    {/* Password */}
                                    <div>
                                        <div className="mb-2 flex items-center justify-between">
                                            <label className="text-xs font-medium text-slate-300">
                                                Password
                                            </label>

                                            <button
                                                type="button"
                                                className="text-xs text-cyan-400 transition hover:text-cyan-300"
                                            >
                                                Forgot password?
                                            </button>
                                        </div>

                                        <div className="relative">
                                            <LockKeyhole
                                                size={18}
                                                className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500"
                                            />

                                            <input
                                                type={
                                                    showPassword
                                                        ? "text"
                                                        : "password"
                                                }
                                                value={password}
                                                onChange={(e) =>
                                                    setPassword(e.target.value)
                                                }
                                                placeholder="Enter your password"
                                                className="h-13 w-full rounded-xl border border-white/10 bg-[#111d2d] px-11 pr-12 text-sm text-white outline-none transition placeholder:text-slate-600 focus:border-cyan-400/50 focus:ring-2 focus:ring-cyan-400/10"
                                            />

                                            <button
                                                type="button"
                                                onClick={() =>
                                                    setShowPassword(!showPassword)
                                                }
                                                className="absolute right-4 top-1/2 -translate-y-1/2 text-slate-500 transition hover:text-cyan-300"
                                            >
                                                {showPassword ? (
                                                    <EyeOff size={18} />
                                                ) : (
                                                    <Eye size={18} />
                                                )}
                                            </button>
                                        </div>
                                    </div>

                                    {/* Remember */}
                                    <label className="flex cursor-pointer items-center gap-3 text-xs text-slate-500">
                                        <input
                                            type="checkbox"
                                            checked={remember}
                                            onChange={(e) =>
                                                setRemember(e.target.checked)
                                            }
                                            className="h-4 w-4 rounded border-white/20 bg-transparent accent-cyan-400"
                                        />

                                        Remember me
                                    </label>

                                    {/* Sign in */}
                                    <button
                                        type="submit"
                                        className="group flex h-13 w-full items-center justify-center gap-3 rounded-xl bg-gradient-to-r from-cyan-500 via-blue-500 to-purple-500 text-sm font-semibold text-white shadow-lg shadow-cyan-500/20 transition hover:scale-[1.01] hover:shadow-cyan-400/30"
                                    >
                                        Sign In

                                        <span className="text-lg transition group-hover:translate-x-1">
                                            →
                                        </span>
                                    </button>
                                </form>

                                {/* Divider */}
                                <div className="my-7 flex items-center gap-4">
                                    <div className="h-px flex-1 bg-white/10" />

                                    <span className="text-xs text-slate-600">
                                        OR
                                    </span>

                                    <div className="h-px flex-1 bg-white/10" />
                                </div>

                                {/* Register */}
                                <p className="text-center text-sm text-slate-500">
                                    Don&apos;t have an account?{" "}
                                    <Link
                                        href="/register"
                                        className="font-medium text-cyan-400 hover:text-cyan-300"
                                    >
                                        Create account
                                    </Link>
                                </p>

                                {/* Security */}
                                <div className="mt-8 flex items-center justify-center gap-2 text-[10px] text-slate-600">
                                    <ShieldCheck size={13} />
                                    Protected by SurakshaNetra Security Engine
                                </div>

                            </div>
                        </div>

                        <p className="mt-5 text-center text-[10px] text-slate-700">
                            Authorized security assessment platform
                        </p>

                    </section>
                </div>
            </div>
        </main>
    );
}

function FeatureCard({
    icon,
    title,
    subtitle,
}: {
    icon: string;
    title: string;
    subtitle: string;
}) {
    return (
        <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4 backdrop-blur-xl transition hover:border-cyan-400/20 hover:bg-white/[0.05]">
            <div className="mb-4 flex h-9 w-9 items-center justify-center rounded-lg border border-cyan-400/20 bg-cyan-400/10 text-lg text-cyan-300">
                {icon}
            </div>

            <p className="text-sm font-semibold">
                {title}
            </p>

            <p className="mt-1 text-xs text-slate-600">
                {subtitle}
            </p>
        </div>
    );
}
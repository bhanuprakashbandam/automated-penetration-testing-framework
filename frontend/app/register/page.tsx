"use client";

import { useState } from "react";
import Link from "next/link";
import { Eye, EyeOff, LockKeyhole, Mail, ShieldCheck, User } from "lucide-react";
import { useRouter } from "next/navigation";

export default function RegisterPage() {
    const router = useRouter();

    const [showPassword, setShowPassword] = useState(false);
    const [showConfirm, setShowConfirm] = useState(false);

    const [name, setName] = useState("");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [confirmPassword, setConfirmPassword] = useState("");
    const [terms, setTerms] = useState(false);

    const handleRegister = (e: React.FormEvent) => {
        e.preventDefault();

        if (!name || !email || !password || !confirmPassword) {
            alert("Please fill all fields.");
            return;
        }

        if (password !== confirmPassword) {
            alert("Passwords do not match.");
            return;
        }

        if (!terms) {
            alert("Please accept the terms.");
            return;
        }

        router.push("/login");
    };

    return (
        <main className="relative min-h-screen overflow-hidden bg-[#030914] text-white">
            <div className="pointer-events-none absolute inset-0">
                <div className="absolute inset-0 bg-[linear-gradient(rgba(34,211,238,0.035)_1px,transparent_1px),linear-gradient(90deg,rgba(34,211,238,0.035)_1px,transparent_1px)] bg-[size:48px_48px]" />

                <div className="absolute left-[-10%] top-[20%] h-[500px] w-[500px] rounded-full bg-cyan-500/10 blur-[130px]" />

                <div className="absolute right-[-10%] top-[10%] h-[550px] w-[550px] rounded-full bg-purple-600/10 blur-[140px]" />

                <div className="absolute bottom-[-15%] left-[35%] h-[400px] w-[600px] rounded-full bg-blue-600/10 blur-[150px]" />
            </div>

            <div className="relative z-10 mx-auto flex min-h-screen max-w-7xl items-center justify-center px-5 py-10 md:px-10">
                <div className="grid w-full items-center gap-12 lg:grid-cols-[1fr_0.9fr]">

                    {/* LEFT */}
                    <section className="hidden lg:block">
                        <div className="mb-10 flex items-center gap-4">
                            <div className="flex h-14 w-14 items-center justify-center rounded-2xl border border-cyan-400/30 bg-cyan-400/10">
                                <ShieldCheck size={30} className="text-cyan-300" />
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

                        <h2 className="text-5xl font-bold leading-tight">
                            Build a
                            <br />
                            <span className="bg-gradient-to-r from-cyan-400 via-blue-400 to-purple-400 bg-clip-text text-transparent">
                                Safer Digital World.
                            </span>
                        </h2>

                        <p className="mt-7 max-w-xl text-base leading-8 text-slate-400">
                            Create your SurakshaNetra account and manage authorized
                            security assessments, findings, evidence, risk and reports
                            from one platform.
                        </p>

                        <div className="mt-10 grid max-w-xl grid-cols-3 gap-3">
                            <InfoCard
                                title="Discover"
                                value="Assets"
                            />

                            <InfoCard
                                title="Analyze"
                                value="Threats"
                            />

                            <InfoCard
                                title="Protect"
                                value="Systems"
                            />
                        </div>

                        <div className="mt-10 flex items-center gap-3">
                            <span className="h-2 w-2 animate-pulse rounded-full bg-emerald-400" />

                            <span className="text-sm text-slate-400">
                                Security Engine Ready
                            </span>
                        </div>
                    </section>

                    {/* REGISTER CARD */}
                    <section className="mx-auto w-full max-w-md">
                        <div className="rounded-3xl border border-white/10 bg-[#0a1422]/95 p-7 shadow-2xl shadow-cyan-950/30 backdrop-blur-2xl md:p-8">

                            <p className="text-xs font-medium tracking-wide text-cyan-400">
                                SECURITY CONSOLE
                            </p>

                            <h2 className="mt-3 text-3xl font-bold">
                                Create Account
                            </h2>

                            <p className="mt-2 text-sm text-slate-500">
                                Create your secure SurakshaNetra account.
                            </p>

                            <form
                                onSubmit={handleRegister}
                                className="mt-7 space-y-4"
                            >

                                {/* Name */}
                                <div>
                                    <label className="mb-2 block text-xs text-slate-300">
                                        Full Name
                                    </label>

                                    <div className="relative">
                                        <User
                                            size={18}
                                            className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500"
                                        />

                                        <input
                                            type="text"
                                            value={name}
                                            onChange={(e) => setName(e.target.value)}
                                            placeholder="Enter your name"
                                            className="h-12 w-full rounded-xl border border-white/10 bg-[#111d2d] px-11 text-sm outline-none placeholder:text-slate-600 focus:border-cyan-400/50"
                                        />
                                    </div>
                                </div>

                                {/* Email */}
                                <div>
                                    <label className="mb-2 block text-xs text-slate-300">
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
                                            onChange={(e) => setEmail(e.target.value)}
                                            placeholder="Enter your email"
                                            className="h-12 w-full rounded-xl border border-white/10 bg-[#111d2d] px-11 text-sm outline-none placeholder:text-slate-600 focus:border-cyan-400/50"
                                        />
                                    </div>
                                </div>

                                {/* Password */}
                                <div>
                                    <label className="mb-2 block text-xs text-slate-300">
                                        Password
                                    </label>

                                    <div className="relative">
                                        <LockKeyhole
                                            size={18}
                                            className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500"
                                        />

                                        <input
                                            type={showPassword ? "text" : "password"}
                                            value={password}
                                            onChange={(e) => setPassword(e.target.value)}
                                            placeholder="Create a password"
                                            className="h-12 w-full rounded-xl border border-white/10 bg-[#111d2d] px-11 pr-12 text-sm outline-none placeholder:text-slate-600 focus:border-cyan-400/50"
                                        />

                                        <button
                                            type="button"
                                            onClick={() => setShowPassword(!showPassword)}
                                            className="absolute right-4 top-1/2 -translate-y-1/2 text-slate-500 hover:text-cyan-300"
                                        >
                                            {showPassword ? (
                                                <EyeOff size={18} />
                                            ) : (
                                                <Eye size={18} />
                                            )}
                                        </button>
                                    </div>
                                </div>

                                {/* Confirm */}
                                <div>
                                    <label className="mb-2 block text-xs text-slate-300">
                                        Confirm Password
                                    </label>

                                    <div className="relative">
                                        <LockKeyhole
                                            size={18}
                                            className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500"
                                        />

                                        <input
                                            type={showConfirm ? "text" : "password"}
                                            value={confirmPassword}
                                            onChange={(e) =>
                                                setConfirmPassword(e.target.value)
                                            }
                                            placeholder="Confirm your password"
                                            className="h-12 w-full rounded-xl border border-white/10 bg-[#111d2d] px-11 pr-12 text-sm outline-none placeholder:text-slate-600 focus:border-cyan-400/50"
                                        />

                                        <button
                                            type="button"
                                            onClick={() => setShowConfirm(!showConfirm)}
                                            className="absolute right-4 top-1/2 -translate-y-1/2 text-slate-500 hover:text-cyan-300"
                                        >
                                            {showConfirm ? (
                                                <EyeOff size={18} />
                                            ) : (
                                                <Eye size={18} />
                                            )}
                                        </button>
                                    </div>
                                </div>

                                {/* Terms */}
                                <label className="flex cursor-pointer gap-3 pt-1 text-xs leading-5 text-slate-500">
                                    <input
                                        type="checkbox"
                                        checked={terms}
                                        onChange={(e) => setTerms(e.target.checked)}
                                        className="mt-1 h-4 w-4 shrink-0 accent-cyan-400"
                                    />

                                    <span>
                                        I agree to use SurakshaNetra only for authorized
                                        security assessments and accept the platform terms.
                                    </span>
                                </label>

                                {/* Button */}
                                <button
                                    type="submit"
                                    className="mt-2 flex h-12 w-full items-center justify-center gap-3 rounded-xl bg-gradient-to-r from-cyan-500 via-blue-500 to-purple-500 text-sm font-semibold shadow-lg shadow-cyan-500/20 transition hover:scale-[1.01]"
                                >
                                    Create Account
                                    <span>→</span>
                                </button>
                            </form>

                            <div className="my-6 flex items-center gap-4">
                                <div className="h-px flex-1 bg-white/10" />

                                <span className="text-xs text-slate-600">
                                    OR
                                </span>

                                <div className="h-px flex-1 bg-white/10" />
                            </div>

                            <p className="text-center text-sm text-slate-500">
                                Already have an account?{" "}
                                <Link
                                    href="/login"
                                    className="font-medium text-cyan-400 hover:text-cyan-300"
                                >
                                    Sign in
                                </Link>
                            </p>

                            <div className="mt-7 flex items-center justify-center gap-2 text-[10px] text-slate-600">
                                <ShieldCheck size={13} />
                                Protected by SurakshaNetra Security Engine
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

function InfoCard({
    title,
    value,
}: {
    title: string;
    value: string;
}) {
    return (
        <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
            <div className="mb-3 h-2 w-2 rounded-full bg-cyan-400 shadow-[0_0_10px_rgba(34,211,238,0.8)]" />

            <p className="text-sm font-semibold">
                {title}
            </p>

            <p className="mt-1 text-xs text-slate-600">
                {value}
            </p>
        </div>
    );
}
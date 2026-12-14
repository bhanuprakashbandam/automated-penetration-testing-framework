"use client";

import {
    AlertTriangle,
    Bell,
    CheckCircle2,
    CircleAlert,
    Info,
    Trash2,
} from "lucide-react";
import { useState } from "react";
import AppShell from "@/components/layout/AppShell";
import GlassCard from "@/components/ui/GlassCard";
import PageHeader from "@/components/ui/PageHeader";

type NotificationType =
    | "critical"
    | "warning"
    | "success"
    | "info";

type Notification = {
    id: number;
    title: string;
    message: string;
    time: string;
    type: NotificationType;
    read: boolean;
};

const initialNotifications: Notification[] = [
    {
        id: 1,
        title: "Critical Finding Detected",
        message:
            "A critical security finding was detected during the latest network assessment.",
        time: "2 minutes ago",
        type: "critical",
        read: false,
    },
    {
        id: 2,
        title: "Assessment Completed",
        message:
            "Assessment ASM-C961942D completed successfully with 12 findings.",
        time: "18 minutes ago",
        type: "success",
        read: false,
    },
    {
        id: 3,
        title: "High Risk Finding",
        message:
            "A high-risk web service exposure requires remediation review.",
        time: "42 minutes ago",
        type: "warning",
        read: false,
    },
    {
        id: 4,
        title: "Evidence Collected",
        message:
            "New technical evidence has been attached to FND-002.",
        time: "1 hour ago",
        type: "info",
        read: true,
    },
    {
        id: 5,
        title: "Report Generated",
        message:
            "The technical assessment report is ready for export.",
        time: "2 hours ago",
        type: "success",
        read: true,
    },
    {
        id: 6,
        title: "Security Engine Online",
        message:
            "SurakshaNetra assessment engine is online and ready.",
        time: "3 hours ago",
        type: "info",
        read: true,
    },
];

const typeConfig = {
    critical: {
        icon: AlertTriangle,
        iconColor: "text-red-400",
        iconBg: "bg-red-400/10",
        border: "border-red-400/20",
        badge: "Critical",
        badgeClass:
            "border-red-400/20 bg-red-400/10 text-red-400",
    },
    warning: {
        icon: CircleAlert,
        iconColor: "text-orange-400",
        iconBg: "bg-orange-400/10",
        border: "border-orange-400/20",
        badge: "Warning",
        badgeClass:
            "border-orange-400/20 bg-orange-400/10 text-orange-400",
    },
    success: {
        icon: CheckCircle2,
        iconColor: "text-emerald-400",
        iconBg: "bg-emerald-400/10",
        border: "border-emerald-400/20",
        badge: "Success",
        badgeClass:
            "border-emerald-400/20 bg-emerald-400/10 text-emerald-400",
    },
    info: {
        icon: Info,
        iconColor: "text-cyan-400",
        iconBg: "bg-cyan-400/10",
        border: "border-cyan-400/20",
        badge: "Info",
        badgeClass:
            "border-cyan-400/20 bg-cyan-400/10 text-cyan-400",
    },
};

export default function NotificationsPage() {
    const [notifications, setNotifications] = useState(
        initialNotifications
    );

    const unreadCount = notifications.filter(
        (notification) => !notification.read
    ).length;

    const markAsRead = (id: number) => {
        setNotifications((current) =>
            current.map((notification) =>
                notification.id === id
                    ? { ...notification, read: true }
                    : notification
            )
        );
    };

    const markAllAsRead = () => {
        setNotifications((current) =>
            current.map((notification) => ({
                ...notification,
                read: true,
            }))
        );
    };

    const deleteNotification = (id: number) => {
        setNotifications((current) =>
            current.filter(
                (notification) => notification.id !== id
            )
        );
    };

    const clearAll = () => {
        setNotifications([]);
    };

    return (
        <AppShell>
            <div className="page-enter min-h-screen px-4 py-6 sm:px-6 lg:px-8">
                <PageHeader
                    title="Notifications"
                    description="Monitor important security events, assessment updates, and system activity."
                    icon={Bell}
                />

                {/* Summary */}
                <div className="mt-6 grid gap-4 sm:grid-cols-3">
                    <GlassCard>
                        <div className="flex items-center gap-4">
                            <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-cyan-400/20 bg-cyan-400/10">
                                <Bell
                                    size={20}
                                    className="text-cyan-400"
                                />
                            </div>

                            <div>
                                <p className="text-xs text-slate-500">
                                    Total Notifications
                                </p>

                                <p className="mt-1 text-2xl font-bold text-white">
                                    {notifications.length}
                                </p>
                            </div>
                        </div>
                    </GlassCard>

                    <GlassCard>
                        <div className="flex items-center gap-4">
                            <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-orange-400/20 bg-orange-400/10">
                                <CircleAlert
                                    size={20}
                                    className="text-orange-400"
                                />
                            </div>

                            <div>
                                <p className="text-xs text-slate-500">
                                    Unread
                                </p>

                                <p className="mt-1 text-2xl font-bold text-white">
                                    {unreadCount}
                                </p>
                            </div>
                        </div>
                    </GlassCard>

                    <GlassCard>
                        <div className="flex items-center gap-4">
                            <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-emerald-400/20 bg-emerald-400/10">
                                <CheckCircle2
                                    size={20}
                                    className="text-emerald-400"
                                />
                            </div>

                            <div>
                                <p className="text-xs text-slate-500">
                                    System Status
                                </p>

                                <p className="mt-1 text-sm font-semibold text-emerald-400">
                                    Operational
                                </p>
                            </div>
                        </div>
                    </GlassCard>
                </div>

                {/* Notification Controls */}
                <GlassCard className="mt-6">
                    <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                        <div>
                            <h2 className="font-semibold text-white">
                                Security Activity
                            </h2>

                            <p className="mt-1 text-xs text-slate-500">
                                Recent events from the SurakshaNetra platform.
                            </p>
                        </div>

                        <div className="flex flex-wrap gap-2">
                            <button
                                onClick={markAllAsRead}
                                disabled={unreadCount === 0}
                                className="flex items-center gap-2 rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-xs text-slate-400 transition hover:border-cyan-400/20 hover:text-cyan-300 disabled:cursor-not-allowed disabled:opacity-40"
                            >
                                <CheckCircle2 size={14} />
                                Mark all read
                            </button>

                            <button
                                onClick={clearAll}
                                disabled={notifications.length === 0}
                                className="flex items-center gap-2 rounded-lg border border-red-400/10 bg-red-400/5 px-3 py-2 text-xs text-red-400 transition hover:bg-red-400/10 disabled:cursor-not-allowed disabled:opacity-40"
                            >
                                <Trash2 size={14} />
                                Clear all
                            </button>
                        </div>
                    </div>
                </GlassCard>

                {/* Notifications */}
                <div className="mt-6 space-y-3">
                    {notifications.length === 0 ? (
                        <GlassCard>
                            <div className="flex flex-col items-center justify-center py-14 text-center">
                                <div className="flex h-14 w-14 items-center justify-center rounded-full border border-emerald-400/20 bg-emerald-400/10">
                                    <CheckCircle2
                                        size={25}
                                        className="text-emerald-400"
                                    />
                                </div>

                                <h3 className="mt-5 text-lg font-semibold text-white">
                                    All Clear
                                </h3>

                                <p className="mt-2 max-w-md text-sm text-slate-500">
                                    There are no notifications waiting for your
                                    attention.
                                </p>
                            </div>
                        </GlassCard>
                    ) : (
                        notifications.map((notification) => {
                            const config =
                                typeConfig[notification.type];

                            const Icon = config.icon;

                            return (
                                <GlassCard
                                    key={notification.id}
                                    className={`transition ${!notification.read
                                            ? "border-cyan-400/10 bg-white/[0.035]"
                                            : "opacity-80"
                                        }`}
                                >
                                    <div className="flex gap-4">
                                        {/* Icon */}
                                        <div
                                            className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border ${config.border} ${config.iconBg}`}
                                        >
                                            <Icon
                                                size={20}
                                                className={config.iconColor}
                                            />
                                        </div>

                                        {/* Content */}
                                        <div className="min-w-0 flex-1">
                                            <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
                                                <div>
                                                    <div className="flex flex-wrap items-center gap-2">
                                                        <h3 className="text-sm font-semibold text-white">
                                                            {notification.title}
                                                        </h3>

                                                        <span
                                                            className={`rounded-full border px-2 py-0.5 text-[10px] font-medium ${config.badgeClass}`}
                                                        >
                                                            {config.badge}
                                                        </span>

                                                        {!notification.read && (
                                                            <span className="h-1.5 w-1.5 rounded-full bg-cyan-400 shadow-[0_0_8px_rgba(34,211,238,0.6)]" />
                                                        )}
                                                    </div>

                                                    <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-400">
                                                        {notification.message}
                                                    </p>

                                                    <p className="mt-2 text-[11px] text-slate-600">
                                                        {notification.time}
                                                    </p>
                                                </div>

                                                <div className="flex shrink-0 items-center gap-2">
                                                    {!notification.read && (
                                                        <button
                                                            onClick={() =>
                                                                markAsRead(
                                                                    notification.id
                                                                )
                                                            }
                                                            className="rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-xs text-slate-400 transition hover:border-cyan-400/20 hover:text-cyan-300"
                                                        >
                                                            Mark read
                                                        </button>
                                                    )}

                                                    <button
                                                        onClick={() =>
                                                            deleteNotification(
                                                                notification.id
                                                            )
                                                        }
                                                        className="flex h-8 w-8 items-center justify-center rounded-lg border border-white/10 bg-white/5 text-slate-500 transition hover:border-red-400/20 hover:text-red-400"
                                                        aria-label="Delete notification"
                                                    >
                                                        <Trash2 size={14} />
                                                    </button>
                                                </div>
                                            </div>
                                        </div>
                                    </div>
                                </GlassCard>
                            );
                        })
                    )}
                </div>

                {/* Event Flow */}
                <GlassCard className="mt-6">
                    <div className="flex items-center gap-3">
                        <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-cyan-400/20 bg-cyan-400/10">
                            <Bell
                                size={17}
                                className="text-cyan-400"
                            />
                        </div>

                        <div>
                            <h2 className="font-semibold text-white">
                                Security Event Flow
                            </h2>

                            <p className="mt-1 text-xs text-slate-500">
                                How assessment events will reach the notification
                                system.
                            </p>
                        </div>
                    </div>

                    <div className="mt-6 grid gap-3 md:grid-cols-4">
                        {[
                            "Assessment Event",
                            "Event Manager",
                            "Notification Service",
                            "User Alert",
                        ].map((step, index) => (
                            <div
                                key={step}
                                className="relative rounded-xl border border-white/10 bg-white/[0.025] p-4"
                            >
                                <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-400/10 text-xs font-bold text-cyan-400">
                                    {index + 1}
                                </div>

                                <p className="mt-3 text-sm font-semibold text-white">
                                    {step}
                                </p>

                                {index < 3 && (
                                    <span className="absolute right-[-7px] top-1/2 hidden text-cyan-400/40 md:block">
                                        →
                                    </span>
                                )}
                            </div>
                        ))}
                    </div>
                </GlassCard>

                <div className="mt-6 rounded-xl border border-yellow-400/10 bg-yellow-400/[0.03] p-4">
                    <p className="text-xs leading-6 text-slate-400">
                        Notifications currently use demonstration data. The
                        production version will connect these events to the
                        SurakshaNetra EventManager, assessment engine, and
                        WebSocket notification stream.
                    </p>
                </div>
            </div>
        </AppShell>
    );
}
"use client";

import { useMemo, useState } from "react";
import {
    Activity,
    Globe,
    Monitor,
    Network,
    Search,
    Server,
    ShieldAlert,
    Smartphone,
    Wifi,
} from "lucide-react";

import AppShell from "@/components/layout/AppShell";
import GlassCard from "@/components/ui/GlassCard";
import StatCard from "@/components/ui/StatCard";
import StatusBadge from "@/components/ui/StatusBadge";

type Asset = {
    id: string;
    name: string;
    ip: string;
    type: string;
    os: string;
    ports: number;
    status: "online" | "offline";
    risk: "critical" | "high" | "medium" | "low";
    lastSeen: string;
};

const assets: Asset[] = [
    {
        id: "AST-001",
        name: "Metasploitable",
        ip: "192.168.109.128",
        type: "Server",
        os: "Linux",
        ports: 12,
        status: "online",
        risk: "critical",
        lastSeen: "Just now",
    },
    {
        id: "AST-002",
        name: "Ubuntu Lab",
        ip: "192.168.109.129",
        type: "Server",
        os: "Ubuntu",
        ports: 5,
        status: "online",
        risk: "medium",
        lastSeen: "1 min ago",
    },
    {
        id: "AST-003",
        name: "Windows Test PC",
        ip: "192.168.109.130",
        type: "Workstation",
        os: "Windows",
        ports: 8,
        status: "online",
        risk: "high",
        lastSeen: "2 min ago",
    },
    {
        id: "AST-004",
        name: "Lab Gateway",
        ip: "192.168.109.1",
        type: "Network",
        os: "Router",
        ports: 3,
        status: "online",
        risk: "low",
        lastSeen: "3 min ago",
    },
    {
        id: "AST-005",
        name: "Android Test Device",
        ip: "192.168.109.140",
        type: "Mobile",
        os: "Android",
        ports: 2,
        status: "offline",
        risk: "medium",
        lastSeen: "18 min ago",
    },
];

const filters = [
    "All",
    "Server",
    "Workstation",
    "Network",
    "Mobile",
];

export default function AssetsPage() {
    const [search, setSearch] = useState("");
    const [filter, setFilter] = useState("All");

    const filteredAssets = useMemo(() => {
        return assets.filter((asset) => {
            const matchesSearch =
                asset.name.toLowerCase().includes(search.toLowerCase()) ||
                asset.ip.toLowerCase().includes(search.toLowerCase()) ||
                asset.os.toLowerCase().includes(search.toLowerCase());

            const matchesFilter =
                filter === "All" || asset.type === filter;

            return matchesSearch && matchesFilter;
        });
    }, [search, filter]);

    return (
        <AppShell>
            <div className="relative min-h-screen overflow-hidden">
                <div className="pointer-events-none absolute inset-0">
                    <div className="absolute left-1/4 top-0 h-80 w-80 rounded-full bg-cyan-500/5 blur-3xl" />
                    <div className="absolute right-0 top-1/3 h-96 w-96 rounded-full bg-blue-500/5 blur-3xl" />
                </div>

                <div className="relative p-4 md:p-6 lg:p-8">

                    {/* Header */}
                    <div className="mb-8">
                        <p className="mb-2 text-xs uppercase tracking-[0.2em] text-cyan-400">
                            Attack Surface
                        </p>

                        <h1 className="text-2xl font-bold md:text-3xl">
                            Assets
                        </h1>

                        <p className="mt-2 max-w-2xl text-sm text-slate-500">
                            View discovered hosts, devices, services and their
                            current security status.
                        </p>
                    </div>

                    {/* Stats */}
                    <div className="mb-7 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                        <StatCard
                            title="Total Assets"
                            value="86"
                            description="Across all assessments"
                            icon={Network}
                            iconClass="text-cyan-300"
                        />

                        <StatCard
                            title="Online Assets"
                            value="72"
                            description="Currently reachable"
                            icon={Activity}
                            iconClass="text-emerald-300"
                        />

                        <StatCard
                            title="Open Services"
                            value="184"
                            description="Discovered services"
                            icon={Server}
                            iconClass="text-blue-300"
                        />

                        <StatCard
                            title="High Risk Assets"
                            value="08"
                            description="Require attention"
                            icon={ShieldAlert}
                            iconClass="text-red-300"
                        />
                    </div>

                    {/* Search / Filters */}
                    <GlassCard className="mb-6 p-4">
                        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">

                            <div className="relative w-full lg:max-w-md">
                                <Search
                                    size={17}
                                    className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-600"
                                />

                                <input
                                    value={search}
                                    onChange={(e) =>
                                        setSearch(e.target.value)
                                    }
                                    placeholder="Search asset, IP or OS..."
                                    className="w-full rounded-xl border border-white/10 bg-black/20 py-3 pl-11 pr-4 text-sm text-white outline-none transition placeholder:text-slate-600 focus:border-cyan-400/30"
                                />
                            </div>

                            <div className="flex flex-wrap gap-2">
                                {filters.map((item) => (
                                    <button
                                        key={item}
                                        onClick={() => setFilter(item)}
                                        className={`rounded-lg border px-3 py-2 text-xs transition ${filter === item
                                                ? "border-cyan-400/30 bg-cyan-400/10 text-cyan-300"
                                                : "border-white/10 bg-white/[0.02] text-slate-500 hover:text-white"
                                            }`}
                                    >
                                        {item}
                                    </button>
                                ))}
                            </div>
                        </div>
                    </GlassCard>

                    {/* Asset Registry */}
                    <GlassCard className="overflow-hidden">
                        <div className="flex items-center justify-between border-b border-white/10 px-5 py-4">
                            <div>
                                <h2 className="font-semibold">
                                    Asset Registry
                                </h2>

                                <p className="mt-1 text-xs text-slate-600">
                                    {filteredAssets.length} assets displayed
                                </p>
                            </div>

                            <div className="flex items-center gap-2 text-xs text-emerald-300">
                                <span className="h-2 w-2 rounded-full bg-emerald-400" />
                                Discovery active
                            </div>
                        </div>

                        {/* Desktop */}
                        <div className="hidden overflow-x-auto md:block">
                            <table className="w-full text-left">
                                <thead>
                                    <tr className="border-b border-white/10 text-[10px] uppercase tracking-wider text-slate-600">
                                        <th className="px-5 py-4">
                                            Asset
                                        </th>

                                        <th className="px-5 py-4">
                                            Type
                                        </th>

                                        <th className="px-5 py-4">
                                            Operating System
                                        </th>

                                        <th className="px-5 py-4">
                                            Ports
                                        </th>

                                        <th className="px-5 py-4">
                                            Status
                                        </th>

                                        <th className="px-5 py-4">
                                            Risk
                                        </th>

                                        <th className="px-5 py-4">
                                            Last Seen
                                        </th>
                                    </tr>
                                </thead>

                                <tbody>
                                    {filteredAssets.map((asset) => (
                                        <tr
                                            key={asset.id}
                                            className="border-b border-white/5 transition last:border-0 hover:bg-white/[0.02]"
                                        >
                                            <td className="px-5 py-4">
                                                <div className="flex items-center gap-3">
                                                    <AssetIcon type={asset.type} />

                                                    <div>
                                                        <p className="text-sm font-medium">
                                                            {asset.name}
                                                        </p>

                                                        <p className="mt-1 text-[10px] text-slate-600">
                                                            {asset.ip} · {asset.id}
                                                        </p>
                                                    </div>
                                                </div>
                                            </td>

                                            <td className="px-5 py-4 text-xs text-slate-400">
                                                {asset.type}
                                            </td>

                                            <td className="px-5 py-4 text-xs text-slate-400">
                                                {asset.os}
                                            </td>

                                            <td className="px-5 py-4">
                                                <span className="rounded-lg bg-white/[0.04] px-2.5 py-1 text-xs text-slate-300">
                                                    {asset.ports}
                                                </span>
                                            </td>

                                            <td className="px-5 py-4">
                                                <StatusBadge status={asset.status} />
                                            </td>

                                            <td className="px-5 py-4">
                                                <StatusBadge status={asset.risk} />
                                            </td>

                                            <td className="px-5 py-4 text-xs text-slate-500">
                                                {asset.lastSeen}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>

                        {/* Mobile */}
                        <div className="space-y-3 p-4 md:hidden">
                            {filteredAssets.map((asset) => (
                                <div
                                    key={asset.id}
                                    className="rounded-xl border border-white/10 bg-white/[0.02] p-4"
                                >
                                    <div className="flex items-start justify-between gap-3">
                                        <div className="flex items-center gap-3">
                                            <AssetIcon type={asset.type} />

                                            <div>
                                                <p className="text-sm font-semibold">
                                                    {asset.name}
                                                </p>

                                                <p className="mt-1 text-[10px] text-slate-600">
                                                    {asset.ip}
                                                </p>
                                            </div>
                                        </div>

                                        <StatusBadge status={asset.risk} />
                                    </div>

                                    <div className="mt-4 grid grid-cols-2 gap-3 text-xs">
                                        <Info label="Type" value={asset.type} />
                                        <Info label="OS" value={asset.os} />
                                        <Info
                                            label="Open Ports"
                                            value={String(asset.ports)}
                                        />
                                        <Info
                                            label="Status"
                                            value={asset.status}
                                        />
                                    </div>
                                </div>
                            ))}
                        </div>

                        {filteredAssets.length === 0 && (
                            <div className="p-12 text-center">
                                <Search
                                    size={28}
                                    className="mx-auto mb-3 text-slate-700"
                                />

                                <p className="text-sm text-slate-400">
                                    No assets found
                                </p>

                                <p className="mt-1 text-xs text-slate-600">
                                    Try changing the search or filter.
                                </p>
                            </div>
                        )}
                    </GlassCard>

                    {/* Footer note */}
                    <div className="mt-5 flex items-center gap-2 text-[10px] text-slate-600">
                        <ShieldAlert size={13} />
                        Asset information shown here will come from the
                        assessment engine after API integration.
                    </div>
                </div>
            </div>
        </AppShell>
    );
}

function AssetIcon({ type }: { type: string }) {
    const icons: Record<string, React.ElementType> = {
        Server,
        Workstation: Monitor,
        Network,
        Mobile: Smartphone,
    };

    const Icon = icons[type] ?? Globe;

    return (
        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-cyan-400/10 bg-cyan-400/[0.06]">
            <Icon size={18} className="text-cyan-300" />
        </div>
    );
}

function Info({
    label,
    value,
}: {
    label: string;
    value: string;
}) {
    return (
        <div className="rounded-lg border border-white/5 bg-white/[0.02] p-3">
            <p className="text-[10px] text-slate-600">
                {label}
            </p>

            <p className="mt-1 text-xs text-slate-300">
                {value}
            </p>
        </div>
    );
}
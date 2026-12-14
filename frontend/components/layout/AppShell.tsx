"use client";

import Sidebar from "./Sidebar";
import Topbar from "./Topbar";

export default function AppShell({
    children,
}: {
    children: React.ReactNode;
}) {
    return (
        <div className="min-h-screen bg-[#050816] text-white">

            <Sidebar />

            <Topbar />

            <main className="min-h-screen pt-20 lg:pl-64">
                <div className="min-h-[calc(100vh-5rem)]">
                    {children}
                </div>
            </main>

        </div>
    );
}
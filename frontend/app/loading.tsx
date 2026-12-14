export default function Loading() {
    return (
        <main className="flex min-h-screen items-center justify-center bg-[#030914] text-white">
            <div className="text-center">
                <div className="relative mx-auto mb-6 h-14 w-14">
                    <div className="absolute inset-0 animate-ping rounded-2xl bg-cyan-400/10" />

                    <div className="relative flex h-14 w-14 items-center justify-center rounded-2xl border border-cyan-400/20 bg-cyan-400/10">
                        <div className="h-6 w-6 animate-spin rounded-full border-2 border-cyan-400/20 border-t-cyan-400" />
                    </div>
                </div>

                <p className="text-sm font-medium">
                    Loading Security Console
                </p>

                <p className="mt-2 text-xs text-slate-600">
                    Initializing SurakshaNetra...
                </p>
            </div>
        </main>
    );
}
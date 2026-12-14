export default function Loading({
    text = "Loading...",
}: {
    text?: string;
}) {
    return (
        <div className="flex min-h-[300px] items-center justify-center">
            <div className="text-center">
                <div className="mx-auto mb-4 h-9 w-9 animate-spin rounded-full border-2 border-cyan-400/20 border-t-cyan-400" />

                <p className="text-sm text-slate-500">
                    {text}
                </p>
            </div>
        </div>
    );
}
"use client";
import { useEffect, useState } from "react";
import { supabase } from "@/lib/supabaseClient";
import { useRouter } from "next/navigation";

type Signal = {
	id: number;
	symbol: string;
	timeframe: string;
	side: "BUY" | "SELL" | "NEUTRAL";
	price: number;
	reasons: string;
	generated_at: string;
};

export default function Dashboard() {
	const [signals, setSignals] = useState<Signal[]>([]);
	const [userChecked, setUserChecked] = useState(false);
	const router = useRouter();

	useEffect(() => {
		supabase.auth.getUser().then(({ data }) => {
			if (!data.user) router.replace("/");
			setUserChecked(true);
		});
	}, [router]);

	useEffect(() => {
		if (!userChecked) return;
		(async () => {
			const { data } = await supabase
				.from("signals")
				.select("*")
				.order("generated_at", { ascending: false })
				.limit(200);
			if (data) setSignals(data as Signal[]);
		})();

		const channel = supabase
			.channel("signals-realtime")
			.on(
				"postgres_changes",
				{ event: "INSERT", schema: "public", table: "signals" },
				(payload) => {
					setSignals((prev) => [payload.new as Signal, ...prev].slice(0, 200));
				}
			)
			.subscribe();

		return () => {
			supabase.removeChannel(channel);
		};
	}, [userChecked]);

	const signOut = async () => {
		await supabase.auth.signOut();
		router.replace("/");
	};

	return (
		<div className="min-h-screen bg-slate-950 text-slate-100">
			<div className="max-w-6xl mx-auto p-6">
				<div className="flex items-center justify-between mb-6">
					<h1 className="text-2xl font-bold">PURPOSE BOT — 30m Signals</h1>
					<button onClick={signOut} className="px-4 py-2 bg-rose-600 rounded hover:bg-rose-700">
						Logout
					</button>
				</div>

				<div className="grid grid-cols-1 md:grid-cols-3 gap-4">
					{signals.map((s) => (
						<div key={s.id} className="rounded-lg p-4 border border-white/10 bg-white/5">
							<div className="flex items-center justify-between">
								<span className="text-sm opacity-70">{s.timeframe}</span>
								<span
									className={`text-xs px-2 py-1 rounded ${
										s.side === "BUY" ? "bg-emerald-600" : s.side === "SELL" ? "bg-rose-600" : "bg-slate-600"
									}`}
								>
									{s.side}
								</span>
							</div>
							<div className="mt-2 text-lg font-semibold">
								{s.symbol} @ ${Number(s.price).toFixed(2)}
							</div>
							<div className="mt-1 text-sm opacity-80">{s.reasons}</div>
							<div className="mt-2 text-xs opacity-60">
								{new Date(s.generated_at).toLocaleString()}
							</div>
						</div>
					))}
				</div>

				{signals.length === 0 && (
					<div className="mt-10 text-center opacity-70">Waiting for signals…</div>
				)}
			</div>
		</div>
	);
}
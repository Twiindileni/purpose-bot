"use client";

import { useEffect } from "react";

export default function Error({ error, reset }: { error: Error & { digest?: string }; reset: () => void; }) {
	useEffect(() => {
		console.error(error);
	}, [error]);

	return (
		<div className="min-h-screen flex items-center justify-center bg-slate-950 text-slate-100">
			<div className="max-w-md w-full p-6 rounded-xl bg-white/5 border border-white/10">
				<h2 className="text-xl font-semibold mb-2">Something went wrong</h2>
				<p className="text-sm opacity-80 mb-4">{error.message || "Unexpected error"}</p>
				<button
					onClick={() => reset()}
					className="px-4 py-2 bg-emerald-600 rounded hover:bg-emerald-700"
				>
					Try again
				</button>
			</div>
		</div>
	);
}
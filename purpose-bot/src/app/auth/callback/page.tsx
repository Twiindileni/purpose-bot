"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { supabase } from "@/lib/supabaseClient";

export default function AuthCallback() {
	const router = useRouter();
	const [message, setMessage] = useState("Confirming your email…");

	useEffect(() => {
		(async () => {
			try {
				const { data, error } = await supabase.auth.exchangeCodeForSession(window.location.href);
				if (error) {
					setMessage(`Error: ${error.message}`);
					return;
				}
				setMessage("Email confirmed. Welcome to PURPOSE BOT! Redirecting…");
				setTimeout(() => router.replace("/dashboard"), 1200);
			} catch (e: any) {
				setMessage(e?.message || "Unexpected error during confirmation");
			}
		})();
	}, [router]);

	return (
		<div className="min-h-screen flex items-center justify-center bg-slate-950 text-slate-100">
			<div className="max-w-md w-full p-6 rounded-xl bg-white/5 border border-white/10 text-center">
				<h1 className="text-2xl font-bold mb-2">PURPOSE BOT</h1>
				<p className="opacity-90">{message}</p>
			</div>
		</div>
	);
}
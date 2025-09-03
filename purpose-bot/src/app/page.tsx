"use client";
import { useState } from "react";
import { supabase } from "@/lib/supabaseClient";
import { useRouter } from "next/navigation";

export default function Home() {
	const [email, setEmail] = useState("");
	const [pwd, setPwd] = useState("");
	const [error, setError] = useState<string | null>(null);
	const [loading, setLoading] = useState(false);
	const router = useRouter();

	const signUp = async () => {
		setError(null);
		if (!email || !pwd) {
			setError("Email and password are required");
			return;
		}
		setLoading(true);
		try {
			const { data, error } = await supabase.auth.signUp({
				email,
				password: pwd,
				options: {
					emailRedirectTo: typeof window !== "undefined" ? `${window.location.origin}/auth/callback` : undefined,
				},
			});
			if (error) {
				setError(error.message);
				return;
			}
			if (!data.session) {
				const { error: loginErr } = await supabase.auth.signInWithPassword({ email, password: pwd });
				if (loginErr) {
					setError(loginErr.message);
					return;
				}
			}
			router.push("/dashboard");
		} catch (e: any) {
			console.error(e);
			setError(e?.message || "Registration failed");
		} finally {
			setLoading(false);
		}
	};

	const signIn = async () => {
		setError(null);
		if (!email || !pwd) {
			setError("Email and password are required");
			return;
		}
		setLoading(true);
		try {
			const { error } = await supabase.auth.signInWithPassword({ email, password: pwd });
			if (error) {
				setError(error.message);
				return;
			}
			router.push("/dashboard");
		} catch (e: any) {
			console.error(e);
			setError(e?.message || "Login failed");
		} finally {
			setLoading(false);
		}
	};

	const signInWithGoogle = async () => {
		setError(null);
		try {
			await supabase.auth.signInWithOAuth({
				provider: "google",
				options: {
					redirectTo: typeof window !== "undefined" ? `${window.location.origin}/auth/callback` : undefined,
				},
			});
		} catch (e: any) {
			console.error(e);
			setError(e?.message || "Google sign-in failed");
		}
	};

	return (
		<div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-900 to-slate-800 text-white">
			<div className="w-full max-w-md bg-white/10 backdrop-blur rounded-xl p-8 shadow-xl border border-white/10">
				<h1 className="text-3xl font-bold mb-6 text-center">PURPOSE BOT</h1>
				<p className="text-sm text-center opacity-80 mb-6">Sign in or create an account to view 30m trading signals</p>
				<div className="space-y-3">
					<button onClick={signInWithGoogle} className="w-full py-2 bg-white text-slate-900 rounded hover:bg-slate-200">
						Continue with Google
					</button>
					<div className="flex items-center gap-3 my-3 opacity-60 text-xs">
						<div className="flex-1 h-px bg-white/20" />
						<span>or</span>
						<div className="flex-1 h-px bg-white/20" />
					</div>
					<input
						className="w-full px-4 py-2 rounded bg-white/20 border border-white/30 focus:outline-none"
						placeholder="Email"
						type="email"
						value={email}
						onChange={(e) => setEmail(e.target.value)}
					/>
					<input
						className="w-full px-4 py-2 rounded bg-white/20 border border-white/30 focus:outline-none"
						placeholder="Password"
						type="password"
						value={pwd}
						onChange={(e) => setPwd(e.target.value)}
					/>
					{error && <div className="text-red-300 text-sm">{error}</div>}
					<div className="flex gap-3">
						<button
							onClick={signIn}
							className="flex-1 py-2 bg-emerald-500 rounded hover:bg-emerald-600 disabled:opacity-60"
							disabled={loading}
						>
							{loading ? "Loading..." : "Login"}
						</button>
						<button
							onClick={signUp}
							className="flex-1 py-2 bg-indigo-500 rounded hover:bg-indigo-600 disabled:opacity-60"
							disabled={loading}
						>
							{loading ? "Loading..." : "Register"}
						</button>
					</div>
				</div>
			</div>
		</div>
	);
}
export default function NotFound() {
	return (
		<div className="min-h-screen flex items-center justify-center bg-slate-950 text-slate-100">
			<div className="max-w-md w-full p-6 rounded-xl bg-white/5 border border-white/10 text-center">
				<h2 className="text-2xl font-bold mb-2">Page not found</h2>
				<p className="opacity-80">The page you are looking for does not exist.</p>
			</div>
		</div>
	);
}
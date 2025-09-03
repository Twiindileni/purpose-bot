-- Signals table
create table if not exists public.signals (
	id bigserial primary key,
	symbol text not null,
	timeframe text not null check (timeframe in ('30m')),
	side text not null check (side in ('BUY','SELL','NEUTRAL')),
	price numeric not null,
	reasons text not null,
	generated_at timestamptz not null default now()
);

-- RLS and policies (read for anon, insert with service role)
alter table public.signals enable row level security;

create policy "Allow read to anon" on public.signals
	for select using (true);

-- Inserts should be done server-side with service role only
-- No public insert policy
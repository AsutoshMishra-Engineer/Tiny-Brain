-- Supabase SQL Schema for Tiny Brain Conversations

-- 1. Create table for conversation sessions
create table if not exists public.conversations (
    id uuid primary key default gen_random_uuid(),
    title text default 'New Conversation',
    created_at timestamp with time zone default now()
);

-- 2. Create table for individual messages
create table if not exists public.messages (
    id uuid primary key default gen_random_uuid(),
    conversation_id uuid references public.conversations(id) on delete cascade,
    role text check (role in ('user', 'assistant')),
    content text not null,
    tokens_count int default 0,
    created_at timestamp with time zone default now()
);

-- 3. Enable Row Level Security (RLS)
alter table public.conversations enable row level security;
alter table public.messages enable row level security;

-- 4. Allow public anonymous read & insert policies (for web client)
create policy "Allow anonymous read on conversations" on public.conversations
    for select using (true);

create policy "Allow anonymous insert on conversations" on public.conversations
    for insert with check (true);

create policy "Allow anonymous read on messages" on public.messages
    for select using (true);

create policy "Allow anonymous insert on messages" on public.messages
    for insert with check (true);

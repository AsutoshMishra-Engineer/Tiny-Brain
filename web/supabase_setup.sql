-- Supabase SQL Schema for Tiny Brain Conversations
-- Safe to run more than once.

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
    content text not null check (char_length(content) <= 5000),
    tokens_count int default 0,
    created_at timestamp with time zone default now()
);

-- 3. Enable Row Level Security (RLS)
alter table public.conversations enable row level security;
alter table public.messages enable row level security;

-- 4. Remove the old public READ policies: with them, anyone holding the public anon key
--    could download every user's conversations.
drop policy if exists "Allow anonymous read on conversations" on public.conversations;
drop policy if exists "Allow anonymous read on messages" on public.messages;

-- 5. The web client may only INSERT (log) messages. Reading them back is limited to the
--    Supabase dashboard or the service-role key, which must never be put in the web page.
drop policy if exists "Allow anonymous insert on conversations" on public.conversations;
create policy "Allow anonymous insert on conversations" on public.conversations
    for insert with check (true);

drop policy if exists "Allow anonymous insert on messages" on public.messages;
create policy "Allow anonymous insert on messages" on public.messages
    for insert with check (true);

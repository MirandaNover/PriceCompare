-- Initial database schema for Fort PriceCompare.

create extension if not exists pgcrypto;

create table if not exists parts (
    id uuid primary key default gen_random_uuid(),
    mpn text not null unique,
    description text,
    manufacturer text,
    created_at timestamptz default now()
);

create table if not exists vendors (
    id uuid primary key default gen_random_uuid(),
    name text not null unique,
    api_key text,
    metadata jsonb,
    created_at timestamptz default now()
);

create table if not exists part_vendor_map (
    id uuid primary key default gen_random_uuid(),
    part_id uuid not null references parts(id) on delete cascade,
    vendor_id uuid not null references vendors(id) on delete cascade,
    vendor_sku text,
    created_at timestamptz default now(),
    unique (part_id, vendor_id)
);

create table if not exists offers (
    id uuid primary key default gen_random_uuid(),
    part_id uuid not null references parts(id) on delete cascade,
    vendor_id uuid not null references vendors(id) on delete cascade,
    sku text,
    currency text default 'USD',
    unit_price numeric(10,4) not null,
    moq int default 1,
    multiples int default 1,
    stock int,
    lead_time_days int,
    shipping_cost numeric(10,2),
    landed_cost numeric(12,2),
    quote_url text,
    expires_at timestamptz,
    created_at timestamptz default now()
);

create table if not exists boms (
    id uuid primary key default gen_random_uuid(),
    filename text not null,
    original_name text,
    uploaded_by text,
    created_at timestamptz default now()
);

create table if not exists bom_lines (
    id uuid primary key default gen_random_uuid(),
    bom_id uuid not null references boms(id) on delete cascade,
    line_no int not null,
    mpn text not null,
    quantity int not null,
    reference text,
    created_at timestamptz default now()
);

create table if not exists comparisons (
    id uuid primary key default gen_random_uuid(),
    bom_id uuid references boms(id) on delete cascade,
    summary jsonb not null,
    created_at timestamptz default now()
);

create table if not exists agent_skills (
    id uuid primary key default gen_random_uuid(),
    name text not null unique,
    description text not null,
    args jsonb not null default '{}'::jsonb,
    created_at timestamptz default now()
);

create table if not exists agent_events (
    id uuid primary key default gen_random_uuid(),
    type text not null,
    payload jsonb not null default '{}'::jsonb,
    created_at timestamptz default now()
);

create table if not exists jobs (
    id uuid primary key default gen_random_uuid(),
    status text not null default 'pending',
    detail text,
    result jsonb,
    created_at timestamptz default now(),
    updated_at timestamptz default now()
);

create table if not exists cad_jobs (
    id uuid primary key default gen_random_uuid(),
    filename text not null,
    vendor text not null,
    material text not null,
    process text not null,
    thickness numeric,
    quantity int not null,
    status text not null default 'pending',
    quote_id text,
    quote_url text,
    total_price numeric,
    currency text,
    lead_time_days int,
    last_error text,
    delete_after timestamptz,
    created_at timestamptz default now(),
    updated_at timestamptz default now()
);


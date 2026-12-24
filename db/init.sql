CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

CREATE TABLE sources(
    id   SERIAL PRIMARY KEY,
    code TEXT UNIQUE NOT NULL,
    country CHAR(2) NOT NULL,
    market TEXT NOT NULL CHECK(market IN ('local', 'global')),
    base_url TEXT NOT NULL,
    default_currency CHAR(3) NOT NULL
);
CREATE TABLE car_models(
    id SERIAL PRIMARY KEY,
    make TEXT NOT NULL,
    model TEXT NOT NULL,
    aliases TEXT[] NOT NULL DEFAULT '{}',
    UNIQUE(make, model)
);
CREATE INDEX ON car_models USING gin(aliases);
CREATE TABLE listings (
    id BIGSERIAL PRIMARY KEY,
    source_id INT NOT NULL REFERENCES sources(id),
    external_id TEXT NOT NULL,
    url TEXT NOT NULL,
    model_id INT REFERENCES car_models(id),
    model_raw TEXT,
    title TEXT,
    year SMALLINT,
    mileage_km INT,
    engine_cc INT,
    fuel TEXT,
    transmission TEXT,
    body_type TEXT,
    price NUMERIC(14, 2) NOT NULL,
    currency CHAR(3) NOT NULL,
    price_usd NUMERIC(14,2),
    city TEXT,
    country CHAR(2) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    posted_at TIMESTAMPTZ,
    scraped_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (source_id, external_id)
);
CREATE INDEX ON listings(model_id, year) WHERE is_active;
CREATE TABLE fx_rates(
    rate_date DATE NOT NULL,
    currency CHAR(3) NOT NULL,
    uzs_per_unit NUMERIC(18, 6) NOT NULL,
    PRIMARY KEY (rate_date, currency)
);
CREATE TABLE import_rules(
    id SERIAL PRIMARY KEY,
    country CHAR(2) NOT NULL DEFAULT 'UZ',
    rule JSONB NOT NULL,
    source_url TEXT NOT NULL,
    effective_from DATE NOT NULL,
    effective_to DATE
);
CREATE TABLE shipping_routes (
    from_country CHAR(2) NOT NULL,
    to_country CHAR(2) NOT NULL DEFAULT 'UZ',
    cost_usd NUMERIC(10,2) NOT NULL,
    days INT,
    source_note TEXT,
    updated_at DATE NOT NULL,
    PRIMARY KEY (from_country, to_country)
);
CREATE TABLE documents(
    id BIGSERIAL PRIMARY KEY,
    kind TEXT NOT NULL,
    title TEXT,
    url TEXT,
    lang TEXT
);
CREATE TABLE chunks(
    id BIGSERIAL PRIMARY KEY,
    document_id BIGINT REFERENCES documents(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}',
    embedding vector(1024) NOT NULL,
    tsv tsvector GENERATED ALWAYS AS(to_tsvector('simple', content )) STORED
);
CREATE INDEX ON chunks USING hnsw(embedding vector_cosine_ops);
CREATE INDEX ON chunks USING gin(tsv);

INSERT INTO sources (code, country, market, base_url, default_currency) VALUES
 ('olx_uz', 'UZ', 'local', 'https://www.olx.uz', 'UZS');
CREATE TABLE chat_messages (
    id BIGSERIAL PRIMARY KEY,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    display TEXT,
    meta JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX ON chat_messages (session_id, id);

CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    email TEXT UNIQUE,
    username TEXT UNIQUE,
    password_hash TEXT,
    google_sub TEXT UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE chat_sessions (
    session_id TEXT PRIMARY KEY,
    owner TEXT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX ON chat_sessions (owner, updated_at DESC);

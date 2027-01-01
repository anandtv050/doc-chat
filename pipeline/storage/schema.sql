-- docchat database schema (PostgreSQL 16 + pgvector)
-- Idempotent: safe to run on every app start (init_db).
-- Existing tables get new columns with ADD COLUMN IF NOT EXISTS.
-- users.plan and users.questions_used are no longer used for limits (see
-- usage_counters). users.plan is still read at login; drop both after that.

CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- =====================================================================
-- 1. USERS
-- =====================================================================
CREATE TABLE IF NOT EXISTS users (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email         TEXT NOT NULL UNIQUE,
    google_sub    TEXT UNIQUE,
    name          TEXT,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Old columns; see the note at the top.
ALTER TABLE users ADD COLUMN IF NOT EXISTS plan           TEXT NOT NULL DEFAULT 'free';
ALTER TABLE users ADD COLUMN IF NOT EXISTS questions_used INT  NOT NULL DEFAULT 0;

ALTER TABLE users ADD COLUMN IF NOT EXISTS role         TEXT NOT NULL DEFAULT 'user';    -- 'user' | 'admin'
ALTER TABLE users ADD COLUMN IF NOT EXISTS status       TEXT NOT NULL DEFAULT 'active';  -- 'active' | 'blocked'
ALTER TABLE users ADD COLUMN IF NOT EXISTS last_seen_at TIMESTAMPTZ;

DO $$ BEGIN
    ALTER TABLE users ADD CONSTRAINT users_role_chk   CHECK (role IN ('user', 'admin'));
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
    ALTER TABLE users ADD CONSTRAINT users_status_chk CHECK (status IN ('active', 'blocked'));
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

-- =====================================================================
-- 2. PLANS  (limits live here, never hard-coded)
-- =====================================================================
CREATE TABLE IF NOT EXISTS plans (
    id                 TEXT PRIMARY KEY,                -- 'free' | 'plus' | 'pro'
    name               TEXT NOT NULL,
    price_cents        INT  NOT NULL DEFAULT 0,          -- 500 = $5.00
    monthly_questions  INT,                              -- NULL = unlimited
    max_documents      INT,                              -- NULL = unlimited
    max_file_mb        INT  NOT NULL DEFAULT 25,
    features           JSONB NOT NULL DEFAULT '{}'::jsonb,
    is_active          BOOLEAN NOT NULL DEFAULT TRUE,
    sort_order         INT  NOT NULL DEFAULT 0
);

-- Most pages one document may have. Added once, so later edits to the numbers stay.
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns
                   WHERE table_name = 'plans' AND column_name = 'max_pages') THEN
        ALTER TABLE plans ADD COLUMN max_pages INT;       -- NULL = no limit
    END IF;
END $$;

-- Free plan: 1 question and 1 document in total (period handled in code).
-- This only fills an empty table: edits made in the database are kept.
INSERT INTO plans (id, name, price_cents, monthly_questions, max_documents, max_file_mb, features, sort_order) VALUES
    ('free', 'Free',    0,    1,    1, 25, '{"multi_doc": false, "mcp": false}', 0),
    ('plus', 'Plus',  500,  300,   20, 50, '{"multi_doc": true,  "mcp": false}', 1),
    ('pro',  'Pro',  1200, 1000,  100, 100,'{"multi_doc": true,  "mcp": true}',  2)
ON CONFLICT (id) DO NOTHING;
-- Fill the page limits where none is set yet (new databases and ones from before the column).
UPDATE plans SET max_pages = CASE id WHEN 'free' THEN 50 WHEN 'plus' THEN 300 ELSE 1000 END
WHERE max_pages IS NULL AND id IN ('free', 'plus', 'pro');

-- =====================================================================
-- 3. SUBSCRIPTIONS  (no active row = user is on 'free')
-- =====================================================================
CREATE TABLE IF NOT EXISTS subscriptions (
    id                        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id                   UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    plan_id                   TEXT NOT NULL REFERENCES plans(id),
    status                    TEXT NOT NULL DEFAULT 'active'
                              CHECK (status IN ('active', 'canceled', 'past_due', 'expired')),
    current_period_start      TIMESTAMPTZ NOT NULL DEFAULT now(),
    current_period_end        TIMESTAMPTZ,
    provider                  TEXT NOT NULL DEFAULT 'manual',   -- 'manual' | 'lemonsqueezy' | 'paddle' ...
    provider_subscription_id  TEXT,
    created_at                TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at                TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- At most one active subscription per user.
CREATE UNIQUE INDEX IF NOT EXISTS uq_subscriptions_one_active
    ON subscriptions(user_id) WHERE status = 'active';
CREATE UNIQUE INDEX IF NOT EXISTS uq_subscriptions_provider_id
    ON subscriptions(provider, provider_subscription_id) WHERE provider_subscription_id IS NOT NULL;

-- =====================================================================
-- 4. DOCUMENTS
-- =====================================================================
CREATE TABLE IF NOT EXISTS documents (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    file_name   TEXT NOT NULL,
    page_count  INT,
    status      TEXT NOT NULL DEFAULT 'processing',     -- 'processing' | 'ready' | 'failed'
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

ALTER TABLE documents ADD COLUMN IF NOT EXISTS pages_done          INT NOT NULL DEFAULT 0;
ALTER TABLE documents ADD COLUMN IF NOT EXISTS suggested_questions JSONB;
ALTER TABLE documents ADD COLUMN IF NOT EXISTS size_bytes          BIGINT;
ALTER TABLE documents ADD COLUMN IF NOT EXISTS error               TEXT;          -- why ingest failed
ALTER TABLE documents ADD COLUMN IF NOT EXISTS hidden_chars        INT NOT NULL DEFAULT 0;  -- invisible text dropped
ALTER TABLE documents ADD COLUMN IF NOT EXISTS deleted_at          TIMESTAMPTZ;   -- soft delete

CREATE INDEX IF NOT EXISTS idx_documents_user ON documents(user_id) WHERE deleted_at IS NULL;

-- =====================================================================
-- 5. CHUNKS  (unchanged)
-- =====================================================================
CREATE TABLE IF NOT EXISTS chunks (
    id           BIGSERIAL PRIMARY KEY,
    document_id  UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    user_id      UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    chunk_index  INT  NOT NULL,
    page_number  INT  NOT NULL,
    text         TEXT NOT NULL,
    embedding    VECTOR(384) NOT NULL,
    text_search  TSVECTOR GENERATED ALWAYS AS (to_tsvector('english', text)) STORED
);

CREATE INDEX IF NOT EXISTS idx_chunks_user_doc   ON chunks(user_id, document_id);
CREATE INDEX IF NOT EXISTS idx_chunks_text_search ON chunks USING GIN (text_search);

-- =====================================================================
-- 6. MESSAGES  (chat history: one row per question and per answer)
-- =====================================================================
CREATE TABLE IF NOT EXISTS messages (
    id           BIGSERIAL PRIMARY KEY,
    user_id      UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    document_id  UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    role         TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    text         TEXT NOT NULL,
    pages        JSONB NOT NULL DEFAULT '[]'::jsonb,   -- cited pages, assistant only
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

UPDATE messages SET pages = '[]'::jsonb WHERE pages IS NULL;
ALTER TABLE messages ALTER COLUMN pages SET DEFAULT '[]'::jsonb;
ALTER TABLE messages ALTER COLUMN pages SET NOT NULL;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS top_score  REAL;      -- best vector similarity
ALTER TABLE messages ADD COLUMN IF NOT EXISTS llm_called BOOLEAN;   -- false = skipped by threshold

CREATE INDEX IF NOT EXISTS idx_messages_doc ON messages(document_id, created_at);
CREATE INDEX IF NOT EXISTS idx_messages_document ON messages(user_id, document_id, id);

-- =====================================================================
-- 7. USAGE_EVENTS  (append-only ledger: source of truth for cost)
-- =====================================================================
CREATE TABLE IF NOT EXISTS usage_events (
    id           BIGSERIAL PRIMARY KEY,
    user_id      UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    document_id  UUID REFERENCES documents(id) ON DELETE SET NULL,
    message_id   BIGINT REFERENCES messages(id) ON DELETE SET NULL,
    kind         TEXT NOT NULL CHECK (kind IN (
                     'question', 'upload', 'embedding', 'suggestions',
                     'citation_click', 'copy')),
    model        TEXT,                                -- e.g. 'gpt-4o', 'bge-small-en-v1.5'
    tokens_in    INT NOT NULL DEFAULT 0,
    tokens_out   INT NOT NULL DEFAULT 0,
    cost_usd     NUMERIC(10, 6) NOT NULL DEFAULT 0,
    latency_ms   INT,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

ALTER TABLE usage_events ADD COLUMN IF NOT EXISTS error TEXT;   -- set when the call failed

CREATE INDEX IF NOT EXISTS idx_usage_events_user_time ON usage_events(user_id, created_at);
CREATE INDEX IF NOT EXISTS idx_usage_events_kind_time ON usage_events(kind, created_at);

-- =====================================================================
-- 8. USAGE_COUNTERS  (fast limit checks; one row per user per period)
-- Limit check must be atomic, e.g.:
--   UPDATE usage_counters SET questions_used = questions_used + 1, updated_at = now()
--   WHERE user_id = %s AND period_start = %s AND questions_used < %s
--   RETURNING questions_used;
-- No row returned -> limit reached -> 402, do not call the LLM.
-- =====================================================================
CREATE TABLE IF NOT EXISTS usage_counters (
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    period_start        DATE NOT NULL,                -- free: signup date; paid: billing period start
    questions_used      INT NOT NULL DEFAULT 0,
    documents_uploaded  INT NOT NULL DEFAULT 0,
    cost_usd            NUMERIC(10, 6) NOT NULL DEFAULT 0,
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, period_start)
);

-- =====================================================================
-- 9. ANSWER_SOURCES  (which chunks each answer used: for debugging/eval)
-- =====================================================================
CREATE TABLE IF NOT EXISTS answer_sources (
    message_id      BIGINT NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
    chunk_id        BIGINT NOT NULL REFERENCES chunks(id)   ON DELETE CASCADE,
    rank            INT    NOT NULL,          -- position after RRF (1 = best)
    vector_score    REAL,                     -- cosine similarity, NULL if not in vector top-k
    keyword_rank    INT,                      -- rank in keyword search, NULL if not found
    rrf_score       REAL,
    used_in_prompt  BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (message_id, chunk_id)
);

-- =====================================================================
-- 10. MESSAGE_FEEDBACK  (thumbs up / down on answers)
-- =====================================================================
CREATE TABLE IF NOT EXISTS message_feedback (
    id          BIGSERIAL PRIMARY KEY,
    message_id  BIGINT NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
    user_id     UUID NOT NULL REFERENCES users(id)    ON DELETE CASCADE,
    rating      SMALLINT NOT NULL CHECK (rating IN (-1, 1)),
    reason      TEXT CHECK (reason IN ('wrong_answer', 'not_in_document', 'incomplete', 'wrong_page', 'other')),
    comment     TEXT,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (message_id, user_id)              -- one vote per user per answer (can be changed)
);

CREATE INDEX IF NOT EXISTS idx_feedback_negative ON message_feedback(created_at) WHERE rating = -1;

-- =====================================================================
-- 11. ADMIN_AUDIT_LOG  (every admin action is recorded)
-- =====================================================================
CREATE TABLE IF NOT EXISTS admin_audit_log (
    id              BIGSERIAL PRIMARY KEY,
    admin_id        UUID NOT NULL REFERENCES users(id),
    action          TEXT NOT NULL,            -- 'change_plan' | 'reset_usage' | 'block_user' ...
    target_user_id  UUID REFERENCES users(id) ON DELETE SET NULL,
    details         JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_audit_target ON admin_audit_log(target_user_id, created_at);

-- =====================================================================
-- 12. TOOL_WAITLIST  ("Notify me" on Soon tools)
-- =====================================================================
CREATE TABLE IF NOT EXISTS tool_waitlist (
    id          BIGSERIAL PRIMARY KEY,
    user_id     UUID REFERENCES users(id) ON DELETE CASCADE,
    email       TEXT,                         -- for signed-out visitors
    tool        TEXT NOT NULL CHECK (tool IN ('summarize_pdf', 'excel', 'csv', 'multi_file', 'mcp')),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (user_id IS NOT NULL OR email IS NOT NULL)
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_waitlist_user_tool  ON tool_waitlist(user_id, tool) WHERE user_id IS NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS uq_waitlist_email_tool ON tool_waitlist(lower(email), tool) WHERE email IS NOT NULL;

-- =====================================================================
-- 13. TENANT ISOLATION (Row Level Security)
-- The login in DATABASE_URL owns the tables (and may be a superuser, which
-- ignores RLS), so requests switch to one of these roles:
--   docchat_app    user requests and ingest: only the rows of app.user_id
--   docchat_admin  the admin panel: every row
-- =====================================================================
DO $$ BEGIN CREATE ROLE docchat_app NOLOGIN;
EXCEPTION WHEN duplicate_object OR unique_violation THEN NULL; END $$;
DO $$ BEGIN CREATE ROLE docchat_admin NOLOGIN;
EXCEPTION WHEN duplicate_object OR unique_violation THEN NULL; END $$;
GRANT docchat_app, docchat_admin TO CURRENT_USER;

REVOKE ALL ON ALL TABLES IN SCHEMA public FROM docchat_app;
GRANT SELECT ON users, plans, subscriptions TO docchat_app;
GRANT UPDATE (last_seen_at) ON users TO docchat_app;   -- never role or status
GRANT SELECT, INSERT, UPDATE, DELETE
    ON documents, chunks, messages, message_feedback, answer_sources, usage_counters TO docchat_app;
GRANT SELECT, INSERT ON usage_events TO docchat_app;
GRANT ALL ON ALL TABLES IN SCHEMA public TO docchat_admin;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO docchat_app, docchat_admin;

-- With no app.user_id set, the comparison is NULL and no row is visible.
DO $$
DECLARE
    mine TEXT := 'user_id = NULLIF(current_setting(''app.user_id'', true), '''')::uuid';
    rule RECORD;
BEGIN
    FOR rule IN
        SELECT * FROM (VALUES
            ('documents',        mine, mine),
            ('usage_events',     mine, mine),
            ('usage_counters',   mine, mine),
            ('subscriptions',    mine, mine),
            -- a new row must also hang off a parent the user can see
            ('chunks',           mine, mine || ' AND EXISTS (SELECT 1 FROM documents d WHERE d.id = document_id)'),
            ('messages',         mine, mine || ' AND EXISTS (SELECT 1 FROM documents d WHERE d.id = document_id)'),
            ('message_feedback', mine, mine || ' AND EXISTS (SELECT 1 FROM messages m WHERE m.id = message_id)'),
            ('answer_sources',
             'EXISTS (SELECT 1 FROM messages m WHERE m.id = message_id)',
             'EXISTS (SELECT 1 FROM messages m WHERE m.id = message_id)'
             ' AND EXISTS (SELECT 1 FROM chunks c WHERE c.id = chunk_id)')
        ) AS rules(tab, visible, allowed)
    LOOP
        EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', rule.tab);
        EXECUTE format('DROP POLICY IF EXISTS own_rows ON %I', rule.tab);
        EXECUTE format('CREATE POLICY own_rows ON %I TO docchat_app USING (%s) WITH CHECK (%s)',
                       rule.tab, rule.visible, rule.allowed);
        EXECUTE format('DROP POLICY IF EXISTS admin_all ON %I', rule.tab);
        EXECUTE format('CREATE POLICY admin_all ON %I TO docchat_admin USING (true) WITH CHECK (true)', rule.tab);
    END LOOP;
END $$;

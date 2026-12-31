-- PostgreSQL 19 lab snippets (reference; requires a real PostgreSQL instance).
-- Run in psql with two sessions where noted. Do not run destructive parts on production.

-- ===== 1. Seed =====
DROP TABLE IF EXISTS accounts, doctors, jobs, tenant_docs CASCADE;
CREATE TABLE accounts (id int PRIMARY KEY, balance int NOT NULL);
INSERT INTO accounts VALUES (1, 100), (2, 100);

-- ===== 2. Isolation: non-repeatable read (session A + B) =====
-- A: BEGIN; SELECT balance FROM accounts WHERE id=1;      -- 100
-- B: UPDATE accounts SET balance=200 WHERE id=1; COMMIT;
-- A: SELECT balance FROM accounts WHERE id=1;             -- RC sees 200
-- A: COMMIT;
--
-- REPEATABLE READ:
-- A: BEGIN ISOLATION LEVEL REPEATABLE READ;
-- A: SELECT balance FROM accounts WHERE id=1;
-- B: UPDATE accounts SET balance=300 WHERE id=1; COMMIT;
-- A: SELECT balance FROM accounts WHERE id=1;             -- still old value
-- A: UPDATE accounts SET balance=balance+1 WHERE id=1;    -- ERROR 40001
-- A: ROLLBACK;

-- ===== 3. Write skew with SERIALIZABLE retry =====
CREATE TABLE IF NOT EXISTS doctors (id int PRIMARY KEY, on_call boolean);
TRUNCATE doctors;
INSERT INTO doctors VALUES (1, true), (2, true);
-- Two sessions:
-- BEGIN ISOLATION LEVEL SERIALIZABLE;
-- SELECT count(*) FROM doctors WHERE on_call;             -- both see 2
-- UPDATE doctors SET on_call=false WHERE id=1;            -- A
-- UPDATE doctors SET on_call=false WHERE id=2;            -- B
-- COMMIT;                                                 -- at least one 40001; retry
-- In Repeatable Read both may commit -> final 0 on call.

-- ===== 4. Row lock wait + deadlock =====
-- A: BEGIN; UPDATE accounts SET balance=balance-10 WHERE id=1;
-- B: SET lock_timeout='500ms'; UPDATE accounts ... WHERE id=1;  -- ERROR 55P03
-- A: COMMIT;
--
-- Deadlock: A locks 1, B locks 2, then A updates 2, B updates 1 -> one gets 40P01.
SELECT pid, pg_blocking_pids(pid) AS blocked_by, state, wait_event_type, wait_event, left(query, 60)
FROM pg_stat_activity
WHERE cardinality(pg_blocking_pids(pid)) > 0;

-- ===== 5. SKIP LOCKED queue =====
CREATE TABLE IF NOT EXISTS jobs (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  status text NOT NULL DEFAULT 'queued',
  run_at timestamptz DEFAULT now(),
  attempts int DEFAULT 0,
  locked_by text,
  locked_until timestamptz
);
CREATE INDEX IF NOT EXISTS jobs_claim_idx ON jobs (run_at, id) WHERE status = 'queued';
-- Three workers run this concurrently:
WITH next_job AS (
  SELECT id FROM jobs WHERE status='queued' AND run_at <= now()
  ORDER BY run_at, id LIMIT 1 FOR UPDATE SKIP LOCKED
)
UPDATE jobs j SET status='running', attempts=attempts+1,
  locked_by='worker-1', locked_until=now()+interval '5 minutes'
FROM next_job n WHERE j.id=n.id RETURNING j.id, j.attempts;

-- ===== 6. EXPLAIN / indexes =====
CREATE TABLE IF NOT EXISTS orders (
  id bigserial PRIMARY KEY,
  tenant_id int NOT NULL,
  status text NOT NULL,
  email text,
  created_at timestamptz DEFAULT now(),
  amount int
);
-- INSERT INTO orders(tenant_id,status,email,created_at,amount)
-- SELECT g%100, CASE WHEN g%10=0 THEN 'open' ELSE 'paid' END, 'u'||g||'@ex.com', now()-(g||' seconds')::interval, g%1000
-- FROM generate_series(1,500000) g;
-- ANALYZE orders;
CREATE INDEX IF NOT EXISTS idx_orders_tenant_created ON orders(tenant_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_orders_open ON orders(tenant_id, created_at DESC) WHERE status='open';
CREATE INDEX IF NOT EXISTS idx_orders_email ON orders(lower(email));
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM orders WHERE tenant_id = 7 ORDER BY created_at DESC LIMIT 20;

-- ===== 7. RLS (test with non-superuser app_rw) =====
CREATE TABLE IF NOT EXISTS tenant_docs (
  id bigserial PRIMARY KEY, tenant_id int NOT NULL, title text
);
ALTER TABLE tenant_docs ENABLE ROW LEVEL SECURITY;
ALTER TABLE tenant_docs FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS p_tenant_docs ON tenant_docs;
CREATE POLICY p_tenant_docs ON tenant_docs TO app_rw
  USING (tenant_id = current_setting('app.tenant_id', true)::int)
  WITH CHECK (tenant_id = current_setting('app.tenant_id', true)::int);
-- SET ROLE app_rw; BEGIN; SET LOCAL app.tenant_id='42'; SELECT * FROM tenant_docs; COMMIT; RESET ROLE;

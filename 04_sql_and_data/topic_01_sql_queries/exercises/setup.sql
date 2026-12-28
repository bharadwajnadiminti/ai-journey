-- Test data for the exercises of this topic. Run it once:
--   psql -d bot -f setup.sql
-- setseed makes the random numbers the same for everybody (on the same version of PostgreSQL).

DROP TABLE IF EXISTS feedback, llm_calls, conversations, users, models CASCADE;

CREATE TABLE users (id int PRIMARY KEY, name text NOT NULL, department text, joined_on date NOT NULL);
CREATE TABLE models (name text PRIMARY KEY, input_price numeric NOT NULL, output_price numeric NOT NULL);
CREATE TABLE conversations (id int PRIMARY KEY, user_id int REFERENCES users(id), started_at timestamptz NOT NULL);
CREATE TABLE llm_calls (
    id int PRIMARY KEY,
    conversation_id int NOT NULL REFERENCES conversations(id),
    model text NOT NULL REFERENCES models(name),
    input_tokens int NOT NULL,
    output_tokens int NOT NULL,
    duration_ms int NOT NULL,
    status text NOT NULL,
    called_at timestamptz NOT NULL
);
CREATE TABLE feedback (id int PRIMARY KEY, call_id int NOT NULL REFERENCES llm_calls(id), rating int NOT NULL);

SELECT setseed(0.42);

INSERT INTO models VALUES ('small', 0.50, 1.50), ('medium', 1.50, 6.00), ('large', 5.00, 15.00);

INSERT INTO users
SELECT n, 'user_' || lpad(n::text, 2, '0'),
       CASE WHEN n % 9 = 0 THEN NULL ELSE (ARRAY['Support', 'HR', 'IT', 'Sales'])[1 + n % 4] END,
       date '2026-01-01' + n
FROM generate_series(1, 40) AS n;

-- Users 37 to 40 never ask anything. Every 25th conversation is anonymous.
INSERT INTO conversations
SELECT n, CASE WHEN n % 25 = 0 THEN NULL ELSE 1 + floor(random() * 36)::int END,
       timestamptz '2026-04-01 06:00+00' + random() * interval '59 days'
FROM generate_series(1, 600) AS n;

INSERT INTO llm_calls
SELECT row_number() OVER (), c.id,
       (ARRAY['small', 'small', 'small', 'medium', 'medium', 'large'])[1 + floor(random() * 6)::int],
       200 + floor(random() * 3000)::int, 50 + floor(random() * 600)::int,
       300 + floor(power(random(), 4) * 9000)::int,
       CASE WHEN random() < 0.04 THEN 'error' ELSE 'ok' END,
       c.started_at + (s * interval '70 seconds')
FROM conversations c, generate_series(0, 5) AS s
WHERE s <= c.id % 6;

INSERT INTO feedback
SELECT row_number() OVER (), id, 1 + floor(random() * 5)::int
FROM llm_calls WHERE status = 'ok' AND random() < 0.2;

SELECT (SELECT count(*) FROM users) AS users, (SELECT count(*) FROM conversations) AS conversations,
       (SELECT count(*) FROM llm_calls) AS calls, (SELECT count(*) FROM feedback) AS ratings;

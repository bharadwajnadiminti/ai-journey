-- Topic 2 - Exercise 2: Make a slow query fast
--
-- 1. Create a table events with 2 million rows (the command is below).
-- 2. Measure these three queries with EXPLAIN (ANALYZE, BUFFERS), and write down the time, the kind
--    of scan and the number of rows removed:
--      a. the 50 newest events of user 1234
--      b. all events with the status 'failed' of the last 24 hours before 2026-06-01
--      c. the number of events on 15 May 2026, written with  created_at::date = '2026-05-15'
-- 3. Improve all three. You may create AT MOST TWO indexes, and you may rewrite c.
-- 4. Measure again, and make a table: before, after, factor.
-- 5. How large are your indexes? By how much do 10,000 new rows take longer to insert with them?
-- 6. For query a, create an index with the columns the other way round. What does the plan say?

CREATE TABLE events (
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id    int NOT NULL,
    status     text NOT NULL,
    created_at timestamptz NOT NULL,
    payload    text
);

INSERT INTO events (user_id, status, created_at, payload)
SELECT 1 + (random() * 20000)::int,
       CASE WHEN random() < 0.005 THEN 'failed' ELSE 'ok' END,
       timestamptz '2026-04-01' + random() * interval '61 days',
       repeat('x', 80)
FROM generate_series(1, 2000000);

ANALYZE events;

-- Write your code below

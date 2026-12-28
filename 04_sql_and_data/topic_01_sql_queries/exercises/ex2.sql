-- Topic 1 - Exercise 2: Find the wrong number
--
-- For each of the three queries below:
--   1. Run it, and check the result with a second, simple query.
--   2. Write down in a comment what's wrong and why there's no error message.
--   3. Correct it.

-- Report A: number of calls and average rating per model
SELECT l.model, count(l.id) AS calls, round(avg(f.rating), 2) AS rating
FROM llm_calls l
JOIN feedback f ON f.call_id = l.id
GROUP BY l.model;

-- Report B: all users with their number of conversations in May, including those with 0
SELECT u.name, count(c.id) AS conversations
FROM users u
LEFT JOIN conversations c ON c.user_id = u.id
WHERE c.started_at >= '2026-05-01' AND c.started_at < '2026-06-01'
GROUP BY u.name
ORDER BY conversations;

-- Report C: users who aren't in the HR department
SELECT count(*) AS not_hr
FROM users
WHERE department <> 'HR';

-- Write your code below

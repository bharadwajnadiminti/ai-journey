# Exercises for Topic 1: SQL for analysis

[All topics](../../README.md)

**Sub-topics:** [0: SQL from zero](../00_sql_from_zero.md) · [1: Joins, grouping and subqueries](../01_joins_and_grouping.md) · [2: CTEs and window functions](../02_ctes_and_window_functions.md)

Write your answers directly in the files. Read the hints only after you've tried for ten minutes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | What does the assistant cost? | [1](../01_joins_and_grouping.md) | [`ex1.sql`](ex1.sql), [`setup.sql`](setup.sql) | to do |
| Exercise 2 | Find the wrong number | [1](../01_joins_and_grouping.md) | [`ex2.sql`](ex2.sql) | to do |
| Exercise 3 | The last calls of every conversation | [2](../02_ctes_and_window_functions.md) | [`ex3.sql`](ex3.sql) | to do |
| Exercise 4 | Cost per day | [2](../02_ctes_and_window_functions.md) | [`ex4.sql`](ex4.sql) | to do |
| Bonus | Sessions | [2](../02_ctes_and_window_functions.md) | [`bonus.sql`](bonus.sql) | to do |

---

## Exercise 1: What does the assistant cost?

**File:** [`ex1.sql`](ex1.sql), [`setup.sql`](setup.sql) · **Sub-topics:** [1](../01_joins_and_grouping.md)

Calculate costs from tokens and prices, and check your own numbers.

**The full task**

```text
Preparation: create a database called bot and run setup.sql once. It creates 40 users,
600 conversations and about 2,100 calls to three models.

The prices in the table models are in dollars per 1 million tokens.

1. The total cost of all calls with the status 'ok', rounded to 4 decimals.
2. Calls, cost and average duration per model. The most expensive one first.
3. Cost per department. Users without a department appear as 'unknown', and anonymous
   conversations as 'anonymous'.
4. Prove that the departments from 3 add up to the total from 1. If they don't, find out why.
5. The share of failed calls per model in percent, with one decimal.
6. All users who have never started a conversation. Write it with NOT EXISTS, and then with a
   LEFT JOIN.
```

**Hints**

- cost = input_tokens / 1000000.0 * input_price + output_tokens / 1000000.0 * output_price
- Anonymous conversations have no user_id. Which join do you need so that they don't disappear?
- `CASE WHEN c.user_id IS NULL THEN 'anonymous' ELSE coalesce(u.department, 'unknown') END`

**Expected result**

- The sum in 4 is exactly the total from 1.
- In 6, four users are found: user_37 to user_40.

---

## Exercise 2: Find the wrong number

**File:** [`ex2.sql`](ex2.sql) · **Sub-topics:** [1](../01_joins_and_grouping.md)

Three reports run without an error and are wrong anyway. Find out why.

**The full task**

```text
For each of the three queries below:
  1. Run it, and check the result with a second, simple query.
  2. Write down in a comment what's wrong and why there's no error message.
  3. Correct it.
```

**Hints**

- For A, compare with `SELECT model, count(*) FROM llm_calls GROUP BY model`.
- For B, count how many rows the report has. There are 40 users.

**Expected result**

- After the correction, report B has 40 rows, and the first ones have the number 0.

---

## Exercise 3: The last calls of every conversation

**File:** [`ex3.sql`](ex3.sql) · **Sub-topics:** [2](../02_ctes_and_window_functions.md)

Practise the most important pattern with window functions.

**The full task**

```text
1. For every conversation, the last call: conversation, model, status, time.
2. How many conversations ended with an error, in percent of all conversations?
3. For every department, the three users with the highest cost, with their place. Equal costs
   get the same place, without a gap.
4. For every call, by how many percent it was slower or faster than the average of its model.
   Show the ten worst.
5. For every conversation, the time between the first and the second call. Conversations with
   only one call don't appear.
```

**Hints**

- Number 1 is `row_number()`, and number 3 is `dense_rank()`.
- For 3, first calculate the cost per user in a CTE, and rank in the next one.
- For 5, `lead` or `lag` helps, together with a number per conversation.

**Expected result**

- Number 1 returns exactly 600 rows.
- In 5, the time is always 70 seconds (that's how the test data was created).

---

## Exercise 4: Cost per day

**File:** [`ex4.sql`](ex4.sql) · **Sub-topics:** [2](../02_ctes_and_window_functions.md)

Create the data for a chart, with running total and moving average.

**The full task**

```text
Write ONE query with several CTEs. It returns one row for each day from 1 April to 30 May 2026:

  day | calls | cost | cost_so_far_in_month | average_7_days | percent_vs_day_before

1. Days without calls have to appear, with 0.
2. cost_so_far_in_month starts again at 0 on 1 May.
3. average_7_days covers the last 7 days including the current one.
4. percent_vs_day_before must not crash if the day before had a cost of 0.

After that: on which day did the cost in May exceed half of the total cost of May?
```

**Hints**

- `generate_series('2026-04-01'::date, '2026-05-30', '1 day')`
- `PARTITION BY date_trunc('month', day)` for the new start in May
- `nullif(x, 0)` turns 0 into NULL. A division by NULL gives NULL and no error.

**Expected result**

- 60 rows. The last value of cost_so_far_in_month in May is the total cost of May.

---

## Bonus: Sessions

**File:** [`bonus.sql`](bonus.sql) · **Sub-topics:** [2](../02_ctes_and_window_functions.md)

Recognise connected phases of work in a stream of events.

**The full task**

```text
A session is a series of calls by the same user in which there are never more than 24 hours
between two calls. After a longer pause, a new session begins.

1. Give every call of a user the number of its session.
2. For every session: user, beginning, end, number of calls, cost.
3. How many sessions does a user have on average, and how long is the longest one?
4. Explain your solution in five sentences, as if in an interview.

You're not allowed to use Python. One query with CTEs is enough.
```

**Hints**

- Step 1: with `lag`, get the time of the call before.
- Step 2: a column that's 1 if the pause is more than 24 hours (or if there's no call before), and otherwise 0.
- Step 3: the running total of this column is the number of the session.

**Expected result**

- The sum of the calls over all sessions is the number of all calls by users who are known.

-- PesaPap capstone: SQL analysis (SQLite)
-- Database: pesapap.db, built by notebooks/01_cleaning.ipynb
-- Tables: users(user_id, signup_date, county, acquisition_channel, phone_hash)
--         transactions(txn_id, user_id, txn_date, product, amount)   -- amount in KES
--         experiment(user_id, "group", converted)
-- Run from notebooks/03_analysis.ipynb with pd.read_sql(query, con)


-- Q1 (JOIN + GROUP BY): Which acquisition channels bring the most valuable users?
-- LEFT JOIN keeps users who never transacted, so value per user is not inflated.
SELECT u.acquisition_channel,
       COUNT(DISTINCT u.user_id)                                  AS users,
       COUNT(t.txn_id)                                            AS txns,
       ROUND(SUM(t.amount), 0)                                    AS total_value,
       ROUND(SUM(t.amount) * 1.0 / COUNT(DISTINCT u.user_id), 0)  AS value_per_user
FROM users u
LEFT JOIN transactions t ON t.user_id = u.user_id
GROUP BY u.acquisition_channel
ORDER BY value_per_user DESC;


-- Q2 (GROUP BY + HAVING): Which county-product combinations exceed KES 500,000?
-- The threshold keeps the result to the biggest combinations.
SELECT u.county, t.product,
       COUNT(*)                AS txns,
       ROUND(SUM(t.amount), 0) AS total_value
FROM transactions t
JOIN users u ON u.user_id = t.user_id
GROUP BY u.county, t.product
HAVING SUM(t.amount) > 500000
ORDER BY total_value DESC;


-- Q3 (window function RANK): Top 3 spenders inside each channel (pseudonymised IDs only).
-- RANK() restarts for each channel because of PARTITION BY.
WITH user_spend AS (
    SELECT u.user_id, u.acquisition_channel, SUM(t.amount) AS spend
    FROM users u
    JOIN transactions t ON t.user_id = u.user_id
    GROUP BY u.user_id, u.acquisition_channel
)
SELECT user_id, acquisition_channel, ROUND(spend, 0) AS spend, rnk
FROM (SELECT *, RANK() OVER (PARTITION BY acquisition_channel
                             ORDER BY spend DESC) AS rnk
      FROM user_spend)
WHERE rnk <= 3;


-- Q4 (window function LAG): Monthly transaction value and month-on-month growth.
WITH monthly AS (
    SELECT substr(txn_date, 1, 7) AS month,
           COUNT(*)               AS txns,
           SUM(amount)            AS value
    FROM transactions
    GROUP BY 1
)
SELECT month, txns, ROUND(value, 0) AS value,
       ROUND(100.0 * (value - LAG(value) OVER (ORDER BY month))
             / LAG(value) OVER (ORDER BY month), 1) AS mom_growth_pct
FROM monthly;


-- Q5 (cohort retention): share of each signup cohort still transacting 30+ days after signup.
SELECT substr(u.signup_date, 1, 7) AS cohort,
       COUNT(DISTINCT u.user_id)   AS cohort_size,
       COUNT(DISTINCT CASE WHEN t.txn_date >= date(u.signup_date, '+30 days')
                           THEN u.user_id END) AS retained_30d,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN t.txn_date >= date(u.signup_date, '+30 days')
                                         THEN u.user_id END)
             / COUNT(DISTINCT u.user_id), 1) AS retention_pct
FROM users u
LEFT JOIN transactions t ON t.user_id = u.user_id
GROUP BY cohort
ORDER BY cohort;


-- Q6 (experiment): Did variant B convert better than A?
-- "group" is a reserved word in SQL, so it is quoted.
SELECT "group", COUNT(*) AS users, SUM(converted) AS converted,
       ROUND(100.0 * AVG(converted), 2) AS conversion_pct
FROM experiment
GROUP BY "group";

-- Общая картина: сколько клиентов и какая доля ушла
SELECT
    COUNT(*)                         AS clients,
    COUNT(DISTINCT clientnum)        AS unique_clients,
    SUM(is_churned)                  AS churned,
    ROUND(100.0 * AVG(is_churned), 1) AS churn_pct
FROM customers;

-- Скрытые пропуски: значение Unknown по столбцам
SELECT 'education_level' AS column_name,
       SUM(education_level = 'Unknown') AS unknown_clients,
       ROUND(100.0 * AVG(education_level = 'Unknown'), 1) AS unknown_pct
FROM customers
UNION ALL
SELECT 'income_category', SUM(income_category = 'Unknown'),
       ROUND(100.0 * AVG(income_category = 'Unknown'), 1)
FROM customers
UNION ALL
SELECT 'marital_status', SUM(marital_status = 'Unknown'),
       ROUND(100.0 * AVG(marital_status = 'Unknown'), 1)
FROM customers;

-- Логические проверки: везде ожидаем 0
SELECT
    SUM(total_revolving_bal > credit_limit) AS balance_over_limit,
    SUM(ABS(credit_limit - total_revolving_bal - avg_open_to_buy) > 1) AS limit_mismatch,
    SUM(months_inactive_12_mon NOT BETWEEN 0 AND 12) AS bad_inactive_months,
    SUM(total_trans_ct <= 0 OR total_trans_amt <= 0) AS no_transactions
FROM customers;

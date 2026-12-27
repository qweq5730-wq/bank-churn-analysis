-- Отток по числу продуктов банка у клиента
SELECT
    total_relationship_count AS products,
    COUNT(*) AS clients,
    ROUND(100.0 * AVG(is_churned), 1) AS churn_pct
FROM customers
GROUP BY products
ORDER BY products;

-- Отток по числу месяцев без активности за последние 12
SELECT
    months_inactive_12_mon AS inactive_months,
    COUNT(*) AS clients,
    ROUND(100.0 * AVG(is_churned), 1) AS churn_pct
FROM customers
GROUP BY inactive_months
ORDER BY inactive_months;

-- Отток по числу обращений в банк за последние 12 месяцев
SELECT
    contacts_count_12_mon AS contacts,
    COUNT(*) AS clients,
    ROUND(100.0 * AVG(is_churned), 1) AS churn_pct
FROM customers
GROUP BY contacts
ORDER BY contacts;

-- Отток по переносимому долгу на карте
SELECT
    CASE WHEN total_revolving_bal = 0 THEN 'нет долга' ELSE 'есть долг' END AS revolving_balance,
    COUNT(*) AS clients,
    ROUND(100.0 * AVG(is_churned), 1) AS churn_pct
FROM customers
GROUP BY revolving_balance
ORDER BY churn_pct DESC;

-- Отток по квартилям числа транзакций (1 = самые неактивные) и накопленная доля всех ушедших
WITH ranked AS (
    SELECT total_trans_ct, is_churned,
           NTILE(4) OVER (ORDER BY total_trans_ct, clientnum) AS quartile
    FROM customers
)
SELECT
    quartile,
    MIN(total_trans_ct) AS min_trans,
    MAX(total_trans_ct) AS max_trans,
    COUNT(*) AS clients,
    ROUND(100.0 * AVG(is_churned), 1) AS churn_pct,
    ROUND(100.0 * SUM(SUM(is_churned)) OVER (ORDER BY quartile)
          / SUM(SUM(is_churned)) OVER (), 1) AS cum_share_of_churned_pct
FROM ranked
GROUP BY quartile
ORDER BY quartile;

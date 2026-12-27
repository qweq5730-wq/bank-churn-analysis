-- Сколько признаков риска совпало у клиента и какой при этом отток
-- Признаки: 1-2 продукта, 3+ месяца без активности, 3+ обращения, нет переносимого долга
WITH flags AS (
    SELECT is_churned,
           (total_relationship_count <= 2)
         + (months_inactive_12_mon >= 3)
         + (contacts_count_12_mon >= 3)
         + (total_revolving_bal = 0) AS risk_flags
    FROM customers
)
SELECT
    risk_flags,
    COUNT(*) AS clients,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS clients_share_pct,
    ROUND(100.0 * AVG(is_churned), 1) AS churn_pct,
    ROUND(100.0 * SUM(is_churned) / SUM(SUM(is_churned)) OVER (), 1) AS share_of_churned_pct
FROM flags
GROUP BY risk_flags
ORDER BY risk_flags DESC;

-- Группы с самым высоким оттоком (от 100 клиентов)
WITH grouped AS (
    SELECT
        CASE WHEN total_relationship_count <= 2 THEN '1-2' ELSE '3+' END AS products,
        CASE WHEN months_inactive_12_mon >= 3 THEN '3+' ELSE '0-2' END AS inactive_months,
        CASE WHEN contacts_count_12_mon >= 3 THEN '3+' ELSE '0-2' END AS contacts,
        CASE WHEN total_revolving_bal = 0 THEN 'нет' ELSE 'есть' END AS debt,
        COUNT(*) AS clients,
        SUM(is_churned) AS churned,
        AVG(is_churned) AS churn_rate
    FROM customers
    GROUP BY products, inactive_months, contacts, debt
    HAVING COUNT(*) >= 100
)
SELECT
    RANK() OVER (ORDER BY churn_rate DESC) AS place,
    products, inactive_months, contacts, debt, clients, churned,
    ROUND(100.0 * churn_rate, 1) AS churn_pct
FROM grouped
ORDER BY place
LIMIT 10;

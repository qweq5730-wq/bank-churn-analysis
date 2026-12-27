-- Отток по профилю клиента: разница со средним в процентных пунктах
WITH segments AS (
    SELECT 'Пол' AS feature, gender AS segment, is_churned FROM customers
    UNION ALL
    SELECT 'Возраст',
           CASE WHEN customer_age < 35 THEN 'до 35'
                WHEN customer_age < 45 THEN '35-44'
                WHEN customer_age < 55 THEN '45-54'
                ELSE '55+' END,
           is_churned
    FROM customers
    UNION ALL
    SELECT 'Доход', income_category, is_churned FROM customers
    UNION ALL
    SELECT 'Образование', education_level, is_churned FROM customers
    UNION ALL
    SELECT 'Семья', marital_status, is_churned FROM customers
    UNION ALL
    SELECT 'Карта', card_category, is_churned FROM customers
)
SELECT
    feature,
    segment,
    COUNT(*) AS clients,
    ROUND(100.0 * AVG(is_churned), 1) AS churn_pct,
    ROUND(100.0 * (AVG(is_churned) - (SELECT AVG(is_churned) FROM customers)), 1) AS diff_pp
FROM segments
GROUP BY feature, segment
ORDER BY feature, churn_pct DESC;

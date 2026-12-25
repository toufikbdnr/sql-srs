SELECT contract_type AS category,
SUM(refunded_amount) as total
FROM healthcare
GROUP BY contract_type

UNION 

SELECT treatment_type AS category,
SUM(refunded_amount)
FROM healthcare
GROUP BY treatment_type
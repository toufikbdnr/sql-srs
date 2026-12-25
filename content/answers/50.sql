SELECT contract_type, SUM(refunded_amount) as total
FROM healthcare
GROUP BY contract_type
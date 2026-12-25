SELECT contract_type, treatment_type, SUM(refunded_amount)
FROM healthcare
GROUP BY ROLLUP
(contract_type, treatment_type)
ORDER BY contract_type, treatment_type

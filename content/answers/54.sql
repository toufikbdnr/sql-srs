SELECT contract_type, treatment_type, age_group, gender, year,
SUM(refunded_amount)
FROM healthcare
GROUP BY ROLLUP
( contract_type, treatment_type, age_group, gender, year )
ORDER BY contract_type, treatment_type, age_group, gender, year
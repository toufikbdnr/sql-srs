SELECT 
SUM(wage) FILTER (WHERE department = 'IT') As payroll_IT,
SUM(wage) AS total_payroll,
FROM wages
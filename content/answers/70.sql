SELECT department,
MAX(wage ) AS max_wages
FROM wages
GROUP BY department
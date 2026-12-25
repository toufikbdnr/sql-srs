SELECT year, region, department,
SUM(population),
FROM department_population
GROUP BY
CUBE (year, region, department)
--HAVING year NOT NULL
ORDER BY year, region, department
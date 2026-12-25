SELECT year, region, department,
SUM(population),
FROM department_population
GROUP BY
GROUPING SETS ((year, region, department), (year, region), year)
ORDER BY year, region, department
SELECT region, year, SUM(population)
FROM department_population
GROUP BY
GROUPING SETS ((year, region), year)
ORDER BY region, year
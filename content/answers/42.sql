SELECT year, region, SUM(population)
FROM region_population
GROUP BY
GROUPING SETS ((year, region), year)
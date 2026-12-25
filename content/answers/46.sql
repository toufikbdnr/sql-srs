SELECT  year, 
SUM(population) FILTER (WHERE region='IDF') AS 'IDF',
SUM(population) AS total_pop
FROM department_population
GROUP BY "year"
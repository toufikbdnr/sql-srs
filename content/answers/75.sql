SELECT *,
ROW_NUMBER() OVER() AS index
FROM wages_2
ORDER BY department


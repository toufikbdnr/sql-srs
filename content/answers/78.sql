SELECT *,
ROW_NUMBER() OVER(
    PARTITION BY department
    ORDER BY wage DESC, name
) AS index
FROM wages_2
ORDER BY department, index
LIMIT 10

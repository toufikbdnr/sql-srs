SELECT *,
ROW_NUMBER() OVER(
    PARTITION BY sex
    ORDER BY wage DESC, name
) AS index
FROM wages_2
ORDER BY sex, index
LIMIT 10

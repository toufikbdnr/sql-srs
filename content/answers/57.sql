SELECT *,
SUM(weight) OVER(ORDER BY item) AS running_weight,
FROM furniture_data
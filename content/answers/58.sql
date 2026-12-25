SELECT *,
SUM(weight) OVER(ORDER BY item DESC) AS running_weight,
FROM furniture_data
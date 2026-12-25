SELECT *,
SUM(visitor_count) OVER(ORDER BY date) AS running_visitors,
FROM door_sensor
ORDER BY date
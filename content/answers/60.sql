SELECT *,
SUM(visitor_count) OVER() AS total_visitors,
FROM door_sensor
ORDER BY weekday
SELECT *,
AVG(visitor_count) OVER(ORDER BY date) AS average_visitors,
FROM door_sensor
ORDER BY date

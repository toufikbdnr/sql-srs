SELECT *,
AVG(visitor_count) OVER(
    ORDER BY date
    ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
) AS seven_day_moving_average
FROM door_sensor
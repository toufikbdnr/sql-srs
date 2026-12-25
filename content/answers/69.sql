SELECT *,
AVG(visitor_count) OVER(
    ORDER BY date
    ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS seven_day_moving_average,
seven_day_moving_average * 0.8 AS new_threshold
FROM door_sensor

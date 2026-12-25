SELECT *,
SUM(visitor_count) OVER(
    ORDER BY date
    ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS seven_day_running_total,
COUNT(*) OVER(
    ORDER BY date
    ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS seven_day_moving_count,
seven_day_running_total / seven_day_moving_count AS verification,
AVG(visitor_count) OVER(
    ORDER BY date
    ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS seven_day_moving_average
FROM door_sensor
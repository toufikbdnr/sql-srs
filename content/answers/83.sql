SELECT *,
DENSE_RANK() OVER(PARTITION BY department ORDER BY wage DESC) AS index
FROM wages_2
-- WHERE index = 2  -- won't work either
-- HAVING index = 2  -- nice try, but nope
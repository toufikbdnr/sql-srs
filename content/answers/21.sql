
SELECT COALESCE(neighborhood, 'unknown') AS neighborhood_or_unknown, MEAN(price) AS average_price
FROM flat_sales
GROUP BY neighborhood




SELECT town, COUNT(*) AS number_sales
FROM apartment_sales
GROUP BY town
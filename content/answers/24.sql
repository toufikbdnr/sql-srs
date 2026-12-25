SELECT town,
CAST(MEAN(sale_price) AS INTEGER) AS average_price,
COUNT(*) AS number_sales
FROM apartment_sales
GROUP BY town
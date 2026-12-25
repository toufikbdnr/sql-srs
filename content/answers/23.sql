SELECT town,
CAST(MEAN(sale_price) AS INTEGER) AS average_price
FROM apartment_sales
GROUP BY town
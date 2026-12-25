SELECT store_id, NULL AS product_name,
SUM(amount) as sum_amount
FROM stores_3
GROUP BY store_id
SELECT store_id, product_name,
SUM(amount) as sum_amount
FROM stores_3
GROUP BY store_id, product_name
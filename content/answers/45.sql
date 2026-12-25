SELECT store_id,
SUM(amount) FILTER (WHERE product_name = 'redbull') As redbull_amount,
SUM(amount) 
FROM stores_3
GROUP BY store_id
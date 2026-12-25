SELECT store_id,
product_name,
SUM(amount) as total 

FROM stores_3
WHERE "product_name" = 'redbull'
GROUP BY store_id, product_name
SELECT store_id,
product_name,
COALESCE(product_name, 'all_products') AS product_name,
SUM(amount) as sum_amount
FROM stores_3
GROUP BY
GROUPING SETS ((store_id, product_name), store_id)
ORDER BY store_id
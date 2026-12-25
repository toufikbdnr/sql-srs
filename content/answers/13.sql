SELECT *
FROM customers_data_2
LEFT JOIN stores_data_2
USING (customer_id)
LEFT JOIN store_products_data_2
USING (store_id)
FULL OUTER JOIN products_data_2
USING (product_id)
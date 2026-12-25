SELECT * FROM customers_data
LEFT JOIN orders_data
USING (customer_id)
LEFT JOIN order_details_data
USING (order_id)
LEFT JOIN products_data
USING (product_id)
ORDER BY customer_id


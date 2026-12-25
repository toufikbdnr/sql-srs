SELECT *
FROM customers_data_2
LEFT JOIN stores_data_2
USING (customer_id)
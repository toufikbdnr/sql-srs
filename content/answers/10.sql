SELECT * FROM product_sales AS v
LEFT JOIN products USING (product_id)
WHERE product_name = 'OnePlus 9'

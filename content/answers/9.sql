SELECT *
FROM product_sales AS v
LEFT JOIN product_categories AS cp
ON v.product_id=cp.product_id
LEFT JOIN division_categories AS uc
ON cp.category_id=uc.category_id
WHERE uc.division_id = 2


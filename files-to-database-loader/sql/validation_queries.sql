-- 1. All six tables exist
SELECT table_name FROM information_schema.tables
WHERE table_schema = 'public' ORDER BY table_name;

-- 2 & 3. Column names and data types (compare with schemas.json)
SELECT table_name, ordinal_position, column_name, data_type, character_maximum_length
FROM information_schema.columns
WHERE table_schema = 'public'
ORDER BY table_name, ordinal_position;

-- 4. Primary keys and foreign keys
SELECT conrelid::regclass AS table_name, conname, contype, pg_get_constraintdef(oid) AS definition
FROM pg_constraint
WHERE connamespace = 'public'::regnamespace AND contype IN ('p', 'f')
ORDER BY table_name, contype;

-- 5. Record counts (full data: 68883, 172198, 58, 12435, 6, 1345)
SELECT COUNT(*) FROM orders;
SELECT COUNT(*) FROM order_items;
SELECT COUNT(*) FROM categories;
SELECT COUNT(*) FROM customers;
SELECT COUNT(*) FROM departments;
SELECT COUNT(*) FROM products;

-- 6. No duplicates (each should return 0 rows). Run the loader twice, counts must not change.
SELECT order_id, COUNT(*) FROM orders GROUP BY order_id HAVING COUNT(*) > 1;
SELECT order_item_id, COUNT(*) FROM order_items GROUP BY order_item_id HAVING COUNT(*) > 1;
SELECT customer_id, COUNT(*) FROM customers GROUP BY customer_id HAVING COUNT(*) > 1;

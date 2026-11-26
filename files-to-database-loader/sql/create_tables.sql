-- Drops and recreates all six tables.
-- Children are dropped first, parents are created first (foreign key order).

DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS departments;

CREATE TABLE departments (
    department_id INTEGER PRIMARY KEY,
    department_name VARCHAR(45)
);

CREATE TABLE categories (
    category_id INTEGER PRIMARY KEY,
    category_department_id INTEGER REFERENCES departments(department_id),
    category_name VARCHAR(45)
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    product_category_id INTEGER REFERENCES categories(category_id),
    product_name VARCHAR(45),
    product_description VARCHAR(255),
    product_price FLOAT,
    product_image VARCHAR(255)
);

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    customer_fname VARCHAR(45),
    customer_lname VARCHAR(45),
    customer_email VARCHAR(45),
    customer_password VARCHAR(45),
    customer_street VARCHAR(255),
    customer_city VARCHAR(45),
    customer_state VARCHAR(45),
    customer_zipcode VARCHAR(45)
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    order_date TIMESTAMP,
    order_customer_id INTEGER REFERENCES customers(customer_id),
    order_status VARCHAR(45)
);

CREATE TABLE order_items (
    order_item_id INTEGER PRIMARY KEY,
    order_item_order_id INTEGER REFERENCES orders(order_id),
    order_item_product_id INTEGER REFERENCES products(product_id),
    order_item_quantity SMALLINT,
    order_item_subtotal FLOAT,
    order_item_product_price FLOAT
);

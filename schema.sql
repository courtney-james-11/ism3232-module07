-- schema.sql
-- ShelfSmart

CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    current_stock INTEGER NOT NULL,
    average_daily_sales REAL NOT NULL,
    lead_time INTEGER NOT NULL,
    safety_stock INTEGER NOT NULL,
    supplier_id INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id INTEGER PRIMARY KEY,
    supplier_name TEXT NOT NULL,
    phone TEXT NOT NULL,
    email TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS purchase_orders (
    purchase_order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    supplier_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests (
    request_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO suppliers
(supplier_id, supplier_name, phone, email)
VALUES
(1, 'Fresh Foods Distribution', '813-555-0101', 'orders@freshfoods.example'),
(2, 'Sunrise Dairy Supply', '813-555-0102', 'orders@sunrisedairy.example'),
(3, 'Golden Grain Wholesale', '813-555-0103', 'orders@goldengrain.example'),
(4, 'Green Valley Produce', '813-555-0104', 'orders@greenvalley.example'),
(5, 'Prime Meat Distributors', '813-555-0105', 'orders@primemeat.example'),
(6, 'Sunshine Beverage Supply', '813-555-0106', 'orders@sunshinebev.example'),
(7, 'Tropical Harvest Foods', '813-555-0107', 'orders@tropicalharvest.example'),
(8, 'Family Pantry Wholesale', '813-555-0108', 'orders@familypantry.example'),
(9, 'Dairy Fresh Wholesale', '813-555-0109', 'orders@dairyfresh.example'),
(10, 'Country Butcher Supply', '813-555-0110', 'orders@countrybutcher.example');

INSERT OR IGNORE INTO products
(product_id, product_name, category, current_stock, average_daily_sales, lead_time, safety_stock, supplier_id)
VALUES
(1, 'Milk', 'Dairy', 20, 10.0, 3, 5, 1),
(2, 'Eggs', 'Dairy', 12, 8.0, 2, 4, 2),
(3, 'Bread', 'Bakery', 50, 15.0, 2, 5, 3),
(4, 'Apples', 'Produce', 20, 6.0, 4, 8, 4),
(5, 'Chicken', 'Meat', 15, 5.0, 3, 5, 5),
(6, 'Orange Juice', 'Beverages', 40, 7.0, 2, 6, 6),
(7, 'Bananas', 'Produce', 18, 12.0, 2, 6, 7),
(8, 'Rice', 'Pantry', 60, 4.0, 5, 10, 8),
(9, 'Cheese', 'Dairy', 10, 5.0, 3, 5, 9),
(10, 'Ground Beef', 'Meat', 25, 8.0, 2, 7, 10);

INSERT OR IGNORE INTO purchase_orders
(purchase_order_id, product_id, supplier_id, quantity, status)
VALUES
(1, 1, 1, 40, 'ordered'),
(2, 3, 3, 50, 'received'),
(3, 5, 5, 30, 'ordered'),
(4, 7, 7, 45, 'received'),
(5, 10, 10, 35, 'ordered');
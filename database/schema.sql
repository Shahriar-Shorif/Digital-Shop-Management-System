-- database/schema.sql

-- ১. ইউজার টেবিল (লগইন এর জন্য)
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT DEFAULT 'admin', -- admin, staff
    full_name TEXT
);

-- ২. ক্যাটাগরি টেবিল
CREATE TABLE IF NOT EXISTS categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

-- ৩. প্রোডাক্ট টেবিল (বিস্তারিত তথ্য সহ)
CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    barcode TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    category_id INTEGER,
    buy_price REAL DEFAULT 0,
    sell_price REAL NOT NULL,
    stock_qty INTEGER DEFAULT 0,
    added_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(category_id) REFERENCES categories(category_id)
);

-- ৪. ইনভয়েস/মেমো টেবিল (বিক্রির হিসাব)
CREATE TABLE IF NOT EXISTS invoices (
    invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_no TEXT UNIQUE NOT NULL,
    customer_name TEXT,
    total_amount REAL,
    discount REAL DEFAULT 0,
    final_amount REAL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by INTEGER
);

-- ৫. বিক্রিত পণ্যের লিস্ট
CREATE TABLE IF NOT EXISTS invoice_items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    unit_price REAL,
    subtotal REAL,
    FOREIGN KEY(invoice_id) REFERENCES invoices(invoice_id),
    FOREIGN KEY(product_id) REFERENCES products(product_id)
);

-- ডিফল্ট এডমিন ইউজার তৈরি (যদি না থাকে)
INSERT OR IGNORE INTO users (username, password, role, full_name) 
VALUES ('admin', '1234', 'admin', 'Super Admin');
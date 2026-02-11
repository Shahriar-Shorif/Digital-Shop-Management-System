import sqlite3
import hashlib

class DBManager:
    def __init__(self, db_name="shop.db"):
        self.db_name = db_name
        self.create_tables()
        self.create_default_admin()
        self.update_tables() 

    def get_conn(self):
        return sqlite3.connect(self.db_name)

    def create_tables(self):
        conn = self.get_conn()
        cursor = conn.cursor()
        
        # Products
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                barcode TEXT UNIQUE,
                name TEXT,
                buy_price REAL,
                sell_price REAL,
                stock_qty INTEGER
            )
        """)
        
        # Invoices (Sales)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_no TEXT UNIQUE,
                total_amount REAL,
                paid_amount REAL DEFAULT 0,
                due_amount REAL DEFAULT 0,
                payment_method TEXT DEFAULT 'Cash', 
                customer_phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Invoice Items
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS invoice_items (
                item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER,
                product_id INTEGER,
                quantity INTEGER,
                subtotal REAL,
                FOREIGN KEY(invoice_id) REFERENCES invoices(invoice_id),
                FOREIGN KEY(product_id) REFERENCES products(product_id)
            )
        """)

        # Users
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT,
                role TEXT
            )
        """)

        # Customers
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                phone TEXT UNIQUE,
                address TEXT,
                total_due REAL DEFAULT 0
            )
        """)
        
        # Due Payments (Customer)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS due_payments (
                payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                receipt_no TEXT UNIQUE,
                customer_phone TEXT,
                amount REAL,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Expenses
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                expense_id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT,
                amount REAL,
                note TEXT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Returns
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS returns (
                return_id INTEGER PRIMARY KEY AUTOINCREMENT,
                return_no TEXT UNIQUE,
                original_invoice_no TEXT,
                customer_phone TEXT,
                refund_amount REAL,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS return_items (
                ritem_id INTEGER PRIMARY KEY AUTOINCREMENT,
                return_id INTEGER,
                product_id INTEGER,
                quantity INTEGER,
                refund_price REAL,
                FOREIGN KEY(return_id) REFERENCES returns(return_id)
            )
        """)

        # 🔥 NEW: Suppliers Table (মহাজন)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS suppliers (
                supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                phone TEXT UNIQUE,
                company TEXT,
                address TEXT,
                balance REAL DEFAULT 0 
            )
        """)

        # 🔥 NEW: Purchases Table (কেনাকাটা)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS purchases (
                purchase_id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_no TEXT UNIQUE,
                supplier_id INTEGER,
                total_amount REAL,
                paid_amount REAL,
                due_amount REAL,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(supplier_id) REFERENCES suppliers(supplier_id)
            )
        """)

        # 🔥 NEW: Purchase Items
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS purchase_items (
                p_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                purchase_id INTEGER,
                product_id INTEGER,
                quantity INTEGER,
                buy_price REAL,
                subtotal REAL,
                FOREIGN KEY(purchase_id) REFERENCES purchases(purchase_id),
                FOREIGN KEY(product_id) REFERENCES products(product_id)
            )
        """)
        
        # 🔥 NEW: Supplier Payments (মহাজনকে পরিশোধ)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS supplier_payments (
                sp_id INTEGER PRIMARY KEY AUTOINCREMENT,
                supplier_id INTEGER,
                amount REAL,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(supplier_id) REFERENCES suppliers(supplier_id)
            )
        """)

        conn.commit()
        conn.close()

    def update_tables(self):
        conn = self.get_conn()
        cursor = conn.cursor()
        try: cursor.execute("ALTER TABLE invoices ADD COLUMN customer_phone TEXT")
        except: pass
        try: cursor.execute("ALTER TABLE invoices ADD COLUMN payment_method TEXT DEFAULT 'Cash'")
        except: pass
        try: cursor.execute("ALTER TABLE invoices ADD COLUMN paid_amount REAL DEFAULT 0")
        except: pass
        try: cursor.execute("ALTER TABLE invoices ADD COLUMN due_amount REAL DEFAULT 0")
        except: pass
        conn.commit()
        conn.close()

    def create_default_admin(self):
        conn = self.get_conn()
        cursor = conn.cursor()
        hashed_pass = hashlib.sha256("1234".encode()).hexdigest()
        cursor.execute("SELECT count(*) FROM users WHERE username='admin'")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ("admin", hashed_pass, "admin"))
        conn.commit()
        conn.close()

    def fetch_data(self, query, params=()):
        conn = self.get_conn()
        cursor = conn.cursor()
        cursor.execute(query, params)
        data = cursor.fetchall()
        conn.close()
        return data

    # --- Common CRUD ---
    def add_user(self, u, p, r):
        hp = hashlib.sha256(p.encode()).hexdigest()
        try:
            conn = self.get_conn()
            conn.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (u, hp, r))
            conn.commit()
            conn.close()
            return True, "Added"
        except: return False, "Exists"

    def delete_user(self, u):
        if u=='admin': return False, "Cannot delete admin"
        try:
            conn = self.get_conn()
            conn.execute("DELETE FROM users WHERE username=?", (u,))
            conn.commit()
            conn.close()
            return True, "Deleted"
        except: return False, "Error"
    
    def add_customer(self, n, p, a):
        try:
            conn = self.get_conn()
            conn.execute("INSERT INTO customers (name, phone, address) VALUES (?, ?, ?)", (n, p, a))
            conn.commit()
            conn.close()
            return True, "Added"
        except: return False, "Error"

    def delete_customer(self, p):
        try:
            conn = self.get_conn()
            conn.execute("DELETE FROM customers WHERE phone=?", (p,))
            conn.commit()
            conn.close()
            return True, "Deleted"
        except: return False, "Error"

    def update_customer_due(self, phone, amount_paid, receipt_no):
        try:
            conn = self.get_conn()
            conn.execute("UPDATE customers SET total_due = total_due - ? WHERE phone = ?", (amount_paid, phone))
            conn.execute("INSERT INTO due_payments (receipt_no, customer_phone, amount) VALUES (?, ?, ?)", 
                         (receipt_no, phone, amount_paid))
            conn.commit()
            conn.close()
            return True, "Payment Recorded"
        except Exception as e: return False, str(e)

    def process_return(self, return_no, inv_no, phone, total_refund, items_to_return, adjust_due=False):
        try:
            conn = self.get_conn()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO returns (return_no, original_invoice_no, customer_phone, refund_amount) VALUES (?, ?, ?, ?)",
                           (return_no, inv_no, phone, total_refund))
            return_id = cursor.lastrowid
            for p_id, qty, refund_price in items_to_return:
                cursor.execute("INSERT INTO return_items (return_id, product_id, quantity, refund_price) VALUES (?, ?, ?, ?)",
                               (return_id, p_id, qty, refund_price))
                cursor.execute("UPDATE products SET stock_qty = stock_qty + ? WHERE product_id = ?", (qty, p_id))
            if adjust_due and phone != "00000000000":
                cursor.execute("UPDATE customers SET total_due = total_due - ? WHERE phone = ?", (total_refund, phone))
            conn.commit()
            conn.close()
            return True, "Success"
        except Exception as e: return False, str(e)

    # 🔥 NEW: Supplier Functions
    def add_supplier(self, name, phone, company, address):
        try:
            conn = self.get_conn()
            conn.execute("INSERT INTO suppliers (name, phone, company, address) VALUES (?, ?, ?, ?)", 
                         (name, phone, company, address))
            conn.commit()
            conn.close()
            return True, "Supplier Added"
        except sqlite3.IntegrityError: return False, "Phone exists!"
        except Exception as e: return False, str(e)

    def delete_supplier(self, s_id):
        try:
            conn = self.get_conn()
            conn.execute("DELETE FROM suppliers WHERE supplier_id=?", (s_id,))
            conn.commit()
            conn.close()
            return True, "Deleted"
        except Exception as e: return False, str(e)

    # 🔥 NEW: Purchase Processing (Stock Increase)
    def process_purchase(self, invoice_no, supplier_id, total, paid, due, items):
        try:
            conn = self.get_conn()
            cursor = conn.cursor()
            
            # ১. Purchase এন্ট্রি
            cursor.execute("""
                INSERT INTO purchases (invoice_no, supplier_id, total_amount, paid_amount, due_amount) 
                VALUES (?, ?, ?, ?, ?)
            """, (invoice_no, supplier_id, total, paid, due))
            purchase_id = cursor.lastrowid
            
            # ২. আইটেম এন্ট্রি এবং স্টক বাড়ানো
            for p_id, qty, cost, sub in items:
                cursor.execute("""
                    INSERT INTO purchase_items (purchase_id, product_id, quantity, buy_price, subtotal)
                    VALUES (?, ?, ?, ?, ?)
                """, (purchase_id, p_id, qty, cost, sub))
                
                # স্টক বাড়ছে এবং কেনার দাম আপডেট হচ্ছে
                cursor.execute("""
                    UPDATE products SET stock_qty = stock_qty + ?, buy_price = ? 
                    WHERE product_id = ?
                """, (qty, cost, p_id))

            # ৩. সাপ্লায়ারের ব্যালেন্স (বাকি) আপডেট
            if due > 0:
                cursor.execute("UPDATE suppliers SET balance = balance + ? WHERE supplier_id = ?", (due, supplier_id))
            
            conn.commit()
            conn.close()
            return True, "Purchase Successful"
        except Exception as e:
            return False, str(e)

    # 🔥 NEW: Pay Supplier
    def pay_supplier(self, s_id, amount):
        try:
            conn = self.get_conn()
            conn.execute("UPDATE suppliers SET balance = balance - ? WHERE supplier_id = ?", (amount, s_id))
            conn.execute("INSERT INTO supplier_payments (supplier_id, amount) VALUES (?, ?)", (s_id, amount))
            conn.commit()
            conn.close()
            return True, "Payment Successful"
        except Exception as e: return False, str(e)
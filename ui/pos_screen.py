from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QLineEdit, QLabel, QPushButton, 
                             QHeaderView, QFrame, QMessageBox, QComboBox, QInputDialog)
from PyQt6.QtCore import Qt, QTimer
from database.db_manager import DBManager
from modules.receipt_gen import ReceiptGenerator
from datetime import datetime

class POSScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DBManager()
        self.cart = [] 
        self.setup_ui()
        self.load_customers_to_combo()

    def setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(20)

        # === Left Side ===
        left_frame = QFrame()
        left_frame.setObjectName("panelFrame")
        left_layout = QVBoxLayout(left_frame)
        
        # Customer Section
        cust_layout = QHBoxLayout()
        self.combo_customer = QComboBox()
        self.combo_customer.setEditable(True)
        self.combo_customer.setPlaceholderText("Select Customer")
        self.combo_customer.setStyleSheet("padding: 8px; font-size: 14px; background: #2b2b40; color: white; border: 1px solid #555;")
        
        btn_refresh = QPushButton("🔄")
        btn_refresh.setFixedSize(40, 40)
        btn_refresh.clicked.connect(self.load_customers_to_combo)
        
        cust_layout.addWidget(QLabel("👤 Customer:"))
        cust_layout.addWidget(self.combo_customer)
        cust_layout.addWidget(btn_refresh)
        left_layout.addLayout(cust_layout)

        # Barcode Section
        input_layout = QHBoxLayout()
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("Scan Barcode / Product Name...")
        self.barcode_input.setFixedHeight(50)
        self.barcode_input.setStyleSheet("font-size: 18px; padding: 10px; background: #2b2b40; color: white; border: 2px solid #3a3a50; border-radius: 8px;")
        self.barcode_input.returnPressed.connect(self.add_product_by_barcode)
        
        btn_add = QPushButton("➕ Add")
        btn_add.setFixedHeight(50)
        btn_add.clicked.connect(self.add_product_by_barcode)
        btn_add.setStyleSheet("background: #3498db; color: white; font-weight: bold;")
        
        input_layout.addWidget(self.barcode_input)
        input_layout.addWidget(btn_add)
        left_layout.addLayout(input_layout)
        
        self.lbl_status = QLabel("")
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(self.lbl_status)

        # Cart Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Item", "Price", "Qty", "Total", "Action"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.setStyleSheet("background-color: #2b2b40; border: none;")
        left_layout.addWidget(self.table)

        # === Right Side (Payment) ===
        right_frame = QFrame()
        right_frame.setObjectName("panelFrame")
        right_frame.setMaximumWidth(400)
        right_layout = QVBoxLayout(right_frame)
        
        right_layout.addWidget(QLabel("💳 Method:"))
        self.combo_payment = QComboBox()
        self.combo_payment.addItems(["Cash", "bKash", "Nagad", "Card"])
        self.combo_payment.setStyleSheet("padding: 8px; background: #2b2b40; color: white;")
        right_layout.addWidget(self.combo_payment)
        
        right_layout.addSpacing(15)

        self.lbl_total = QLabel("Total: ৳ 0.00")
        self.lbl_total.setStyleSheet("font-size: 25px; font-weight: bold; color: white;")
        right_layout.addWidget(self.lbl_total)

        right_layout.addWidget(QLabel("💰 Paid Amount:"))
        self.input_paid = QLineEdit()
        self.input_paid.setPlaceholderText("0")
        self.input_paid.setStyleSheet("font-size: 25px; font-weight: bold; padding: 10px; background: #2b2b40; color: #00d084; border: 2px solid #00d084;")
        self.input_paid.textChanged.connect(self.calculate_due) 
        right_layout.addWidget(self.input_paid)

        self.lbl_due = QLabel("Due: ৳ 0.00")
        self.lbl_due.setStyleSheet("font-size: 25px; font-weight: bold; color: #e74c3c; margin-top: 10px;")
        right_layout.addWidget(self.lbl_due)

        right_layout.addStretch()

        btn_checkout = QPushButton("✅ CHECKOUT")
        btn_checkout.clicked.connect(self.process_checkout)
        btn_checkout.setStyleSheet("background: #27ae60; color: white; padding: 20px; font-size: 20px; font-weight: bold; border-radius: 10px;")
        right_layout.addWidget(btn_checkout)

        main_layout.addWidget(left_frame, stretch=65)
        main_layout.addWidget(right_frame, stretch=35)

    # --- Logic Functions ---

    def calculate_due(self):
        if not self.cart: return 0,0,0
        total = sum(item['total'] for item in self.cart)
        try:
            paid = float(self.input_paid.text()) if self.input_paid.text() else 0.0
        except ValueError:
            paid = 0.0
        
        due = total - paid
        if due < 0: due = 0 
        
        self.lbl_due.setText(f"Due: ৳ {due:,.2f}")
        return total, paid, due

    def process_checkout(self):
        if not self.cart: 
            QMessageBox.warning(self, "Empty", "Cart is empty!")
            return
            
        total, paid, due = self.calculate_due()
        
        # ডিফল্ট ভেরিয়েবল
        final_name = "Walk-in Customer"
        final_phone = "00000000000"

        # ১. যদি Walk-in Customer সিলেক্ট করা থাকে
        if self.combo_customer.currentIndex() == 0:
            # জিজ্ঞেস করা হবে: আপনি কি ইনফো অ্যাড করতে চান?
            ask = QMessageBox.question(self, "Customer Info", 
                                       "Do you want to add Customer Name & Phone?", 
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            
            if ask == QMessageBox.StandardButton.Yes:
                # ইনপুট নেওয়া
                name_input, ok1 = QInputDialog.getText(self, "Info", "Enter Name:")
                if ok1 and name_input:
                    phone_input, ok2 = QInputDialog.getText(self, "Info", "Enter Phone Number:")
                    if ok2 and phone_input:
                        addr_input, ok3 = QInputDialog.getText(self, "Info", "Enter Address:")
                        final_addr = addr_input if ok3 else "N/A"

                        # 🔥 স্মার্ট চেক: এই নম্বর কি আগে আছে?
                        existing_cust = self.db.fetch_data("SELECT name FROM customers WHERE phone=?", (phone_input,))
                        
                        if existing_cust:
                            # যদি থাকে, তবে পুরানো কাস্টমার সিলেক্ট হবে
                            old_name = existing_cust[0][0]
                            final_name = old_name
                            final_phone = phone_input
                            self.show_temp_message(f"♻️ Existing Customer Found: {old_name}", "cyan")
                        else:
                            # না থাকলে নতুন বানাবে
                            self.db.add_customer(name_input, phone_input, final_addr)
                            final_name = name_input
                            final_phone = phone_input
                            self.show_temp_message(f"✅ New Customer Added", "green")
                        
                        # লিস্ট রিফ্রেশ
                        self.load_customers_to_combo()
                    else:
                        return # ফোন না দিলে ক্যান্সেল
                else:
                    return # নাম না দিলে ক্যান্সেল
            else:
                # যদি No দেয়
                if due > 0:
                    QMessageBox.warning(self, "Error", "Walk-in Customer cannot have Due!\nPlease add name/phone.")
                    return
                # Paid = Total ধরে নেওয়া হবে
                if paid == 0: paid = total

        # ২. যদি নতুন নাম টাইপ করা থাকে কিন্তু লিস্টে নেই
        elif self.combo_customer.currentIndex() == -1:
            curr_text = self.combo_customer.currentText()
            phone_input, ok = QInputDialog.getText(self, "Info", f"Enter Phone for '{curr_text}':")
            if ok and phone_input:
                # এখানেও স্মার্ট চেক
                existing_cust = self.db.fetch_data("SELECT name FROM customers WHERE phone=?", (phone_input,))
                if existing_cust:
                    final_name = existing_cust[0][0]
                    final_phone = phone_input
                    self.show_temp_message(f"♻️ Merged with existing: {final_name}", "cyan")
                else:
                    self.db.add_customer(curr_text, phone_input, "N/A")
                    final_name = curr_text
                    final_phone = phone_input
                self.load_customers_to_combo()
            else:
                return

        # ৩. যদি লিস্ট থেকে সিলেক্ট করা থাকে
        else:
            final_name = self.combo_customer.currentText().split("(")[0].strip()
            final_phone = self.combo_customer.currentData()

        # ফাইনাল কনফার্ম
        msg = f"Total: {total}\nPaid: {paid}\nDue: {due}\nCustomer: {final_name}"
        if QMessageBox.question(self, "Confirm", msg) == QMessageBox.StandardButton.Yes:
            try:
                conn = self.db.get_conn()
                c = conn.cursor()
                
                inv_no = f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                pay_method = self.combo_payment.currentText()
                
                c.execute("INSERT INTO invoices (invoice_no, total_amount, paid_amount, due_amount, payment_method, customer_phone) VALUES (?,?,?,?,?,?)",
                          (inv_no, total, paid, due, pay_method, final_phone))
                inv_id = c.lastrowid
                
                for item in self.cart:
                    c.execute("INSERT INTO invoice_items (invoice_id, product_id, quantity, subtotal) VALUES (?,?,?,?)",
                              (inv_id, item['id'], item['qty'], item['total']))
                    c.execute("UPDATE products SET stock_qty = stock_qty - ? WHERE product_id = ?",
                              (item['qty'], item['id']))
                
                if due > 0:
                    c.execute("UPDATE customers SET total_due = total_due + ? WHERE phone = ?", (due, final_phone))
                
                conn.commit()
                conn.close()
                
                ReceiptGenerator.generate(inv_no, self.cart, total, 
                                          {"name": final_name, "phone": final_phone}, 
                                          pay_method, paid, due)
                
                self.show_temp_message("✅ Sale Complete!", "green")
                self.cart = []
                self.update_cart_table()
                self.input_paid.clear()
                self.lbl_due.setText("Due: ৳ 0.00")
                self.combo_customer.setCurrentIndex(0)
                
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    # --- Helpers ---
    def load_customers_to_combo(self):
        self.combo_customer.clear()
        self.combo_customer.addItem("Walk-in Customer", "00000000000")
        for name, phone in self.db.fetch_data("SELECT name, phone FROM customers"):
            self.combo_customer.addItem(f"{name} ({phone})", phone)

    def add_product_by_barcode(self):
        code = self.barcode_input.text().strip()
        if not code: return
        res = self.db.fetch_data("SELECT product_id, name, sell_price, stock_qty FROM products WHERE barcode=? OR name LIKE ?", (code, f"%{code}%"))
        if res:
            self.add_to_cart(*res[0])
            self.barcode_input.clear()
        else: self.show_temp_message("❌ Not Found", "red")

    def add_to_cart(self, p_id, name, price, stock):
        for item in self.cart:
            if item['id'] == p_id:
                if item['qty']+1 > stock: return
                item['qty'] += 1
                item['total'] = item['qty']*price
                self.update_cart_table()
                self.calculate_due()
                return
        if stock<1: return
        self.cart.append({'id': p_id, 'name': name, 'price': price, 'qty': 1, 'total': price})
        self.update_cart_table()
        self.calculate_due()

    def update_cart_table(self):
        self.table.setRowCount(0)
        total = 0
        for r, i in enumerate(self.cart):
            self.table.insertRow(r)
            self.table.setItem(r,0, QTableWidgetItem(i['name']))
            self.table.setItem(r,1, QTableWidgetItem(str(i['price'])))
            self.table.setItem(r,2, QTableWidgetItem(str(i['qty'])))
            self.table.setItem(r,3, QTableWidgetItem(str(i['total'])))
            btn = QPushButton("❌")
            btn.clicked.connect(lambda _, x=r: self.remove_item(x))
            self.table.setCellWidget(r,4, btn)
            total += i['total']
        self.lbl_total.setText(f"Total: ৳ {total:,.2f}")
        self.table.scrollToBottom()

    def remove_item(self, r):
        del self.cart[r]
        self.update_cart_table()
        self.calculate_due()

    def show_temp_message(self, msg, color):
        self.lbl_status.setText(msg)
        self.lbl_status.setStyleSheet(f"color: {color}; font-weight: bold;")
        QTimer.singleShot(3000, lambda: self.lbl_status.setText(""))
    
    def showEvent(self, e):
        self.load_customers_to_combo()
        super().showEvent(e)
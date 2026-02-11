from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QMessageBox, QLabel, QFrame, QComboBox, 
                             QTabWidget, QInputDialog, QSpinBox, QDoubleSpinBox)
from PyQt6.QtCore import Qt
from database.db_manager import DBManager
from datetime import datetime

class SupplierScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DBManager()
        self.cart = []
        self.setup_ui()
        self.load_suppliers()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # মেইন ট্যাব উইজেট
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabBar::tab { background: #3a3a50; color: white; padding: 10px 20px; font-weight: bold; }
            QTabBar::tab:selected { background: #e67e22; color: white; }
            QTabWidget::pane { border: 1px solid #444; background: #2b2b40; }
        """)

        # ট্যাব ১: কেনাকাটা (Purchase)
        self.tab_purchase = QWidget()
        self.setup_purchase_tab()
        self.tabs.addTab(self.tab_purchase, "🛒 New Purchase (Stock In)")

        # ট্যাব ২: মহাজন তালিকা (Suppliers)
        self.tab_suppliers = QWidget()
        self.setup_supplier_tab()
        self.tabs.addTab(self.tab_suppliers, "👥 Supplier List & Due")

        layout.addWidget(self.tabs)

    # ================= TAB 1: PURCHASE =================
    def setup_purchase_tab(self):
        layout = QHBoxLayout(self.tab_purchase)

        # --- Left: Input Area ---
        left_frame = QFrame()
        left_frame.setMaximumWidth(400)
        l_layout = QVBoxLayout(left_frame)
        
        l_layout.addWidget(QLabel("1. Select Supplier"))
        self.combo_supplier = QComboBox()
        self.combo_supplier.setStyleSheet("padding: 8px; background: #1e1e2d; color: white;")
        l_layout.addWidget(self.combo_supplier)

        l_layout.addWidget(QLabel("2. Add Product"))
        self.input_barcode = QLineEdit()
        self.input_barcode.setPlaceholderText("Scan Barcode / Product Name")
        self.input_barcode.setStyleSheet("padding: 8px; background: #1e1e2d; color: white;")
        self.input_barcode.returnPressed.connect(self.search_product)
        l_layout.addWidget(self.input_barcode)
        
        # Product Info Display
        self.lbl_prod_name = QLabel("Product: None")
        self.lbl_prod_name.setStyleSheet("color: #f39c12; font-weight: bold;")
        l_layout.addWidget(self.lbl_prod_name)

        form = QFormLayout()
        self.spin_qty = QSpinBox()
        self.spin_qty.setRange(1, 10000)
        self.spin_qty.setStyleSheet("padding: 5px; background: #1e1e2d; color: white;")
        
        self.spin_buy_price = QDoubleSpinBox()
        self.spin_buy_price.setRange(0, 1000000)
        self.spin_buy_price.setStyleSheet("padding: 5px; background: #1e1e2d; color: white;")
        
        form.addRow("Quantity:", self.spin_qty)
        form.addRow("Buy Price:", self.spin_buy_price)
        l_layout.addLayout(form)
        
        btn_add = QPushButton("⬇️ Add to Cart")
        btn_add.setStyleSheet("background: #3498db; color: white; padding: 10px; font-weight: bold;")
        btn_add.clicked.connect(self.add_to_cart)
        l_layout.addWidget(btn_add)
        
        l_layout.addStretch()
        layout.addWidget(left_frame)

        # --- Right: Cart & Checkout ---
        right_frame = QFrame()
        r_layout = QVBoxLayout(right_frame)
        
        r_layout.addWidget(QLabel("📋 Purchase Cart"))
        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(5)
        self.cart_table.setHorizontalHeaderLabels(["Product", "Qty", "Rate", "Total", "X"])
        self.cart_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.cart_table.setStyleSheet("background: #1e1e2d; border: none;")
        r_layout.addWidget(self.cart_table)
        
        # Calculation Area
        calc_frame = QFrame()
        calc_layout = QFormLayout(calc_frame)
        
        self.lbl_grand_total = QLabel("0.00")
        self.input_paid = QDoubleSpinBox()
        self.input_paid.setRange(0, 10000000)
        self.input_paid.valueChanged.connect(self.update_due)
        self.lbl_due = QLabel("0.00")
        
        calc_layout.addRow("Total Amount:", self.lbl_grand_total)
        calc_layout.addRow("Paid Amount:", self.input_paid)
        calc_layout.addRow("Due Amount:", self.lbl_due)
        
        r_layout.addWidget(calc_frame)
        
        btn_confirm = QPushButton("✅ CONFIRM PURCHASE")
        btn_confirm.setStyleSheet("background: #27ae60; color: white; padding: 15px; font-weight: bold; font-size: 14px;")
        btn_confirm.clicked.connect(self.confirm_purchase)
        r_layout.addWidget(btn_confirm)
        
        layout.addWidget(right_frame)

    # ================= TAB 2: SUPPLIERS =================
    def setup_supplier_tab(self):
        layout = QHBoxLayout(self.tab_suppliers)
        
        # Left: Add Supplier Form
        left_frame = QFrame()
        left_frame.setMaximumWidth(350)
        l_layout = QVBoxLayout(left_frame)
        l_layout.addWidget(QLabel("➕ Add New Supplier"))
        
        self.sup_name = QLineEdit()
        self.sup_name.setPlaceholderText("Supplier Name")
        self.sup_phone = QLineEdit()
        self.sup_phone.setPlaceholderText("Phone Number")
        self.sup_company = QLineEdit()
        self.sup_company.setPlaceholderText("Company Name")
        self.sup_address = QLineEdit()
        self.sup_address.setPlaceholderText("Address")
        
        for w in [self.sup_name, self.sup_phone, self.sup_company, self.sup_address]:
            w.setStyleSheet("padding: 8px; background: #1e1e2d; color: white; border: 1px solid #555;")
            l_layout.addWidget(w)
            
        btn_save = QPushButton("💾 Save Supplier")
        btn_save.setStyleSheet("background: #e67e22; color: white; padding: 10px; font-weight: bold;")
        btn_save.clicked.connect(self.save_supplier)
        l_layout.addWidget(btn_save)
        l_layout.addStretch()
        layout.addWidget(left_frame)
        
        # Right: Supplier List
        right_frame = QFrame()
        r_layout = QVBoxLayout(right_frame)
        r_layout.addWidget(QLabel("📋 Supplier Ledger (Balance)"))
        
        self.sup_table = QTableWidget()
        self.sup_table.setColumnCount(6)
        self.sup_table.setHorizontalHeaderLabels(["Name", "Company", "Phone", "Balance (Due)", "Pay", "Del"])
        self.sup_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.sup_table.setStyleSheet("background: #1e1e2d; border: none;")
        r_layout.addWidget(self.sup_table)
        
        layout.addWidget(right_frame)

    # ================= LOGIC =================
    
    def load_suppliers(self):
        self.combo_supplier.clear()
        self.sup_table.setRowCount(0)
        
        # Load for Dropdown & Table
        data = self.db.fetch_data("SELECT supplier_id, name, company, phone, balance FROM suppliers")
        
        for row, (sid, name, comp, phone, bal) in enumerate(data):
            # Dropdown
            self.combo_supplier.addItem(f"{name} ({comp})", sid)
            
            # Table
            self.sup_table.insertRow(row)
            self.sup_table.setItem(row, 0, QTableWidgetItem(name))
            self.sup_table.setItem(row, 1, QTableWidgetItem(comp))
            self.sup_table.setItem(row, 2, QTableWidgetItem(phone))
            
            bal_item = QTableWidgetItem(f"{bal:,.2f}")
            if bal > 0: bal_item.setForeground(Qt.GlobalColor.red)
            self.sup_table.setItem(row, 3, bal_item)
            
            # Pay Button
            btn_pay = QPushButton("💰 Pay")
            btn_pay.clicked.connect(lambda _, s=sid, n=name, b=bal: self.pay_supplier(s, n, b))
            self.sup_table.setCellWidget(row, 4, btn_pay)

            # Delete Button
            btn_del = QPushButton("❌")
            btn_del.clicked.connect(lambda _, s=sid: self.delete_supplier(s))
            self.sup_table.setCellWidget(row, 5, btn_del)

    def save_supplier(self):
        name = self.sup_name.text()
        phone = self.sup_phone.text()
        if not name: return
        
        success, msg = self.db.add_supplier(name, phone, self.sup_company.text(), self.sup_address.text())
        if success:
            QMessageBox.information(self, "Success", msg)
            self.sup_name.clear(); self.sup_phone.clear()
            self.load_suppliers()
        else:
            QMessageBox.warning(self, "Error", msg)

    def delete_supplier(self, sid):
        if QMessageBox.question(self, "Confirm", "Delete Supplier?") == QMessageBox.StandardButton.Yes:
            self.db.delete_supplier(sid)
            self.load_suppliers()

    def pay_supplier(self, sid, name, balance):
        amount, ok = QInputDialog.getDouble(self, "Payment", f"Pay to {name}\nCurrent Due: {balance}\nAmount:", 0, 0, balance, 2)
        if ok and amount > 0:
            self.db.pay_supplier(sid, amount)
            self.load_suppliers()
            QMessageBox.information(self, "Success", "Payment Recorded!")

    # --- Purchase Logic ---
    def search_product(self):
        code = self.input_barcode.text().strip()
        if not code: return
        res = self.db.fetch_data("SELECT product_id, name, buy_price FROM products WHERE barcode=?", (code,))
        if res:
            self.curr_prod = res[0]
            self.lbl_prod_name.setText(f"Product: {res[0][1]}")
            self.spin_buy_price.setValue(res[0][2])
            self.spin_qty.setFocus()
        else:
            self.lbl_prod_name.setText("Product: Not Found")
            self.curr_prod = None

    def add_to_cart(self):
        if not hasattr(self, 'curr_prod') or not self.curr_prod: return
        
        pid, name, _ = self.curr_prod
        qty = self.spin_qty.value()
        rate = self.spin_buy_price.value()
        total = qty * rate
        
        self.cart.append({"id": pid, "name": name, "qty": qty, "rate": rate, "total": total})
        self.update_cart_table()
        
        self.input_barcode.clear()
        self.lbl_prod_name.setText("Product: None")
        self.input_barcode.setFocus()

    def update_cart_table(self):
        self.cart_table.setRowCount(0)
        grand_total = 0
        for r, item in enumerate(self.cart):
            self.cart_table.insertRow(r)
            self.cart_table.setItem(r, 0, QTableWidgetItem(item['name']))
            self.cart_table.setItem(r, 1, QTableWidgetItem(str(item['qty'])))
            self.cart_table.setItem(r, 2, QTableWidgetItem(str(item['rate'])))
            self.cart_table.setItem(r, 3, QTableWidgetItem(str(item['total'])))
            
            btn = QPushButton("❌")
            btn.clicked.connect(lambda _, x=r: self.rem_cart(x))
            self.cart_table.setCellWidget(r, 4, btn)
            grand_total += item['total']
            
        self.lbl_grand_total.setText(f"{grand_total:.2f}")
        self.total_amt = grand_total
        self.update_due()

    def rem_cart(self, idx):
        del self.cart[idx]
        self.update_cart_table()

    def update_due(self):
        paid = self.input_paid.value()
        if hasattr(self, 'total_amt'):
            due = self.total_amt - paid
            self.lbl_due.setText(f"{due:.2f}")

    def confirm_purchase(self):
        if not self.cart: return
        if self.combo_supplier.currentIndex() == -1:
            QMessageBox.warning(self, "Error", "Select a Supplier!")
            return

        sid = self.combo_supplier.currentData()
        inv_no = f"PUR-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        paid = self.input_paid.value()
        due = self.total_amt - paid
        
        # Prepare items list for DB: (pid, qty, cost, subtotal)
        items = [(i['id'], i['qty'], i['rate'], i['total']) for i in self.cart]
        
        success, msg = self.db.process_purchase(inv_no, sid, self.total_amt, paid, due, items)
        
        if success:
            QMessageBox.information(self, "Success", "Stock Updated & Purchase Recorded!")
            self.cart = []
            self.update_cart_table()
            self.input_paid.setValue(0)
            self.load_suppliers() # Refresh balance
        else:
            QMessageBox.critical(self, "Error", msg)
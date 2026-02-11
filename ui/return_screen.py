# ui/return_screen.py
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, 
                             QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, 
                             QLabel, QFrame, QSpinBox, QCheckBox)
from PyQt6.QtCore import Qt
from database.db_manager import DBManager
from datetime import datetime

class ReturnScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DBManager()
        self.invoice_items_cache = [] # সার্চ করা ইনভয়েসের ডাটা এখানে থাকবে
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)

        # === 1. Search Bar ===
        search_frame = QFrame()
        search_frame.setStyleSheet("background-color: #2b2b40; border-radius: 10px; padding: 15px;")
        search_layout = QHBoxLayout(search_frame)

        self.input_invoice = QLineEdit()
        self.input_invoice.setPlaceholderText("Enter Invoice No (e.g. INV-2024...)")
        self.input_invoice.setStyleSheet("padding: 10px; font-size: 16px; color: white; border: 1px solid #555;")
        self.input_invoice.returnPressed.connect(self.search_invoice)

        btn_search = QPushButton("🔍 Search Invoice")
        btn_search.setStyleSheet("background-color: #3498db; color: white; padding: 10px; font-weight: bold;")
        btn_search.clicked.connect(self.search_invoice)

        search_layout.addWidget(QLabel("🧾 Invoice Search:"))
        search_layout.addWidget(self.input_invoice)
        search_layout.addWidget(btn_search)
        
        main_layout.addWidget(search_frame)

        # === 2. Invoice Details Info ===
        self.lbl_info = QLabel("Customer: N/A | Date: N/A")
        self.lbl_info.setStyleSheet("font-size: 14px; font-weight: bold; color: #f39c12;")
        main_layout.addWidget(self.lbl_info)

        # === 3. Items Table ===
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Select", "Product Name", "Sold Price", "Sold Qty", "Return Qty", "Refund Amount"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setStyleSheet("background-color: #2b2b40; border: none; gridline-color: #444;")
        main_layout.addWidget(self.table)

        # === 4. Action Buttons ===
        btn_layout = QHBoxLayout()
        
        self.lbl_total_refund = QLabel("Total Refund: ৳ 0.00")
        self.lbl_total_refund.setStyleSheet("font-size: 20px; font-weight: bold; color: #e74c3c;")
        
        btn_process = QPushButton("🔄 Confirm Return")
        btn_process.setFixedSize(200, 50)
        btn_process.setStyleSheet("background-color: #e74c3c; color: white; font-weight: bold; font-size: 16px; border-radius: 5px;")
        btn_process.clicked.connect(self.process_return)

        btn_layout.addWidget(self.lbl_total_refund)
        btn_layout.addStretch()
        btn_layout.addWidget(btn_process)
        
        main_layout.addLayout(btn_layout)

    def search_invoice(self):
        inv_no = self.input_invoice.text().strip()
        if not inv_no: return

        conn = self.db.get_conn()
        cursor = conn.cursor()

        # ইনভয়েস এবং কাস্টমার ইনফো আনা
        cursor.execute("SELECT invoice_id, customer_phone, created_at, paid_amount FROM invoices WHERE invoice_no=?", (inv_no,))
        inv_data = cursor.fetchone()

        if not inv_data:
            QMessageBox.warning(self, "Error", "Invoice not found!")
            conn.close()
            return

        inv_id, phone, date, paid = inv_data
        
        # কাস্টমার নাম আনা
        cursor.execute("SELECT name FROM customers WHERE phone=?", (phone,))
        cust_res = cursor.fetchone()
        cust_name = cust_res[0] if cust_res else "Walk-in"

        self.current_invoice_data = {
            "id": inv_id, "no": inv_no, "phone": phone, "name": cust_name
        }
        self.lbl_info.setText(f"Customer: {cust_name} ({phone}) | Date: {date}")

        # আইটেম আনা
        cursor.execute("""
            SELECT ii.product_id, p.name, ii.subtotal, ii.quantity 
            FROM invoice_items ii
            JOIN products p ON ii.product_id = p.product_id
            WHERE ii.invoice_id = ?
        """, (inv_id,))
        
        rows = cursor.fetchall()
        conn.close()

        self.invoice_items_cache = []
        self.table.setRowCount(0)

        for r, (pid, name, subtotal, qty) in enumerate(rows):
            unit_price = subtotal / qty if qty > 0 else 0
            self.invoice_items_cache.append({"pid": pid, "price": unit_price, "qty": qty})

            self.table.insertRow(r)
            
            # Checkbox
            chk = QCheckBox()
            chk.stateChanged.connect(self.calculate_refund)
            # Center the checkbox
            cell_widget = QWidget()
            chk_layout = QHBoxLayout(cell_widget)
            chk_layout.addWidget(chk)
            chk_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            chk_layout.setContentsMargins(0,0,0,0)
            self.table.setCellWidget(r, 0, cell_widget)
            
            self.table.setItem(r, 1, QTableWidgetItem(name))
            self.table.setItem(r, 2, QTableWidgetItem(f"{unit_price:.2f}"))
            self.table.setItem(r, 3, QTableWidgetItem(str(qty)))
            
            # Spinbox for Return Qty
            spin = QSpinBox()
            spin.setRange(1, qty)
            spin.setValue(1)
            spin.valueChanged.connect(self.calculate_refund)
            self.table.setCellWidget(r, 4, spin)

            self.table.setItem(r, 5, QTableWidgetItem("0.00"))

    def calculate_refund(self):
        total_refund = 0
        for r in range(self.table.rowCount()):
            # চেকবক্স চেক করা (একটু ট্রিকি কারণ উইজেটের ভেতরে আছে)
            cell_widget = self.table.cellWidget(r, 0)
            chk = cell_widget.layout().itemAt(0).widget()
            
            if chk.isChecked():
                spin = self.table.cellWidget(r, 4)
                return_qty = spin.value()
                unit_price = self.invoice_items_cache[r]["price"]
                
                line_total = return_qty * unit_price
                self.table.setItem(r, 5, QTableWidgetItem(f"{line_total:.2f}"))
                total_refund += line_total
            else:
                self.table.setItem(r, 5, QTableWidgetItem("0.00"))
        
        self.lbl_total_refund.setText(f"Total Refund: ৳ {total_refund:,.2f}")
        return total_refund

    def process_return(self):
        total_refund = self.calculate_refund()
        if total_refund <= 0:
            QMessageBox.warning(self, "Error", "Select items to return first!")
            return

        # ফেরত আইটেমগুলোর লিস্ট বানানো
        items_to_return = []
        for r in range(self.table.rowCount()):
            cell_widget = self.table.cellWidget(r, 0)
            chk = cell_widget.layout().itemAt(0).widget()
            
            if chk.isChecked():
                pid = self.invoice_items_cache[r]["pid"]
                spin = self.table.cellWidget(r, 4)
                qty = spin.value()
                price = self.invoice_items_cache[r]["price"] * qty
                items_to_return.append((pid, qty, price))

        cust_phone = self.current_invoice_data["phone"]
        cust_name = self.current_invoice_data["name"]

        # প্রশ্ন: টাকা কি ক্যাশে ফেরত যাবে নাকি Due কমাবে?
        adjust_due = False
        if cust_phone != "00000000000":
            reply = QMessageBox.question(self, "Refund Method", 
                                         f"Customer: {cust_name}\nRefund Amount: {total_refund}\n\nDo you want to adjust with DUE balance?\n(Yes = Reduce Due, No = Cash Refund)",
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                adjust_due = True
        
        # ফাইনাল প্রসেসিং
        return_no = f"RET-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        inv_no = self.current_invoice_data["no"]
        
        success, msg = self.db.process_return(return_no, inv_no, cust_phone, total_refund, items_to_return, adjust_due)
        
        if success:
            QMessageBox.information(self, "Success", f"Return Processed!\nReturn No: {return_no}\nStock Updated.")
            self.table.setRowCount(0)
            self.input_invoice.clear()
            self.lbl_total_refund.setText("Total Refund: ৳ 0.00")
            self.lbl_info.setText("Customer: N/A")
        else:
            QMessageBox.critical(self, "Error", msg)
import os
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QMessageBox, QLabel, QFrame, QDialog, QInputDialog)
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices # 🔥 ক্র্যাশ ফিক্স করার জন্য নতুন ইম্পোর্ট
from database.db_manager import DBManager
from modules.receipt_gen import ReceiptGenerator
from datetime import datetime

class CustomerScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DBManager()
        self.setup_ui()
        self.load_customers()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        
        # Left Side (Add Customer)
        left_frame = QFrame()
        left_frame.setMaximumWidth(350)
        l_layout = QVBoxLayout(left_frame)
        l_layout.addWidget(QLabel("👥 Add Customer"))
        
        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("Name")
        self.input_phone = QLineEdit()
        self.input_phone.setPlaceholderText("Phone")
        self.input_address = QLineEdit()
        self.input_address.setPlaceholderText("Address")
        
        form = QFormLayout()
        form.addRow("Name:", self.input_name)
        form.addRow("Phone:", self.input_phone)
        form.addRow("Address:", self.input_address)
        l_layout.addLayout(form)
        
        btn_save = QPushButton("💾 Save")
        btn_save.clicked.connect(self.save_customer)
        l_layout.addWidget(btn_save)
        l_layout.addStretch()
        layout.addWidget(left_frame)

        # Right Side (Customer List)
        right_frame = QFrame()
        r_layout = QVBoxLayout(right_frame)
        r_layout.addWidget(QLabel("📋 Customer List (With Due Balance)"))
        
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Name", "Phone", "Due (Tk)", "Pay Due", "History", "Del"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        r_layout.addWidget(self.table)
        
        layout.addWidget(right_frame)

    def load_customers(self):
        self.table.setRowCount(0)
        data = self.db.fetch_data("SELECT name, phone, total_due FROM customers ORDER BY total_due DESC")
        
        for row, (name, phone, due) in enumerate(data):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(name))
            self.table.setItem(row, 1, QTableWidgetItem(phone))
            
            due_item = QTableWidgetItem(f"{due:,.2f}")
            if due > 0: due_item.setForeground(Qt.GlobalColor.red)
            self.table.setItem(row, 2, due_item)
            
            # Pay Due Button
            btn_pay = QPushButton("💰 Pay")
            if due > 0:
                btn_pay.setStyleSheet("background: #27ae60; color: white;")
                btn_pay.clicked.connect(lambda _, p=phone, n=name, d=due: self.pay_due(n, p, d))
            else:
                btn_pay.setEnabled(False)
            self.table.setCellWidget(row, 3, btn_pay)

            # History Button
            btn_hist = QPushButton("📜")
            btn_hist.clicked.connect(lambda _, p=phone, n=name: self.view_history(n, p))
            self.table.setCellWidget(row, 4, btn_hist)

            # Delete Button
            btn_del = QPushButton("❌")
            btn_del.clicked.connect(lambda _, p=phone: self.delete_cust(p))
            self.table.setCellWidget(row, 5, btn_del)

    def pay_due(self, name, phone, current_due):
        amount, ok = QInputDialog.getDouble(self, "Due Collection", 
                                            f"Customer: {name}\nCurrent Due: {current_due}\n\nEnter Paid Amount:", 
                                            min=1, max=current_due, decimals=2)
        if ok and amount > 0:
            receipt_no = f"MR-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            success, msg = self.db.update_customer_due(phone, amount, receipt_no)
            
            if success:
                new_balance = current_due - amount
                # রসিদ জেনারেট
                ReceiptGenerator.generate_due_receipt(name, phone, amount, new_balance)
                
                QMessageBox.information(self, "Success", "Payment Recorded!")
                self.load_customers()
            else:
                QMessageBox.warning(self, "Error", msg)

    def view_history(self, name, phone):
        dialog = QDialog(self)
        dialog.setWindowTitle(f"History - {name}")
        dialog.setFixedSize(900, 550)
        layout = QVBoxLayout(dialog)
        
        lbl_info = QLabel("🟢 Sale Invoice | 🔵 Money Receipt (Due Payment)")
        lbl_info.setStyleSheet("font-weight: bold; margin-bottom: 5px;")
        layout.addWidget(lbl_info)
        
        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(["Date", "Ref No", "Type", "Total/Paid", "Due/Bal", "View"])
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        
        # 1. Sales Data
        q_sales = """
            SELECT created_at, invoice_no, 'SALE', total_amount, due_amount 
            FROM invoices WHERE customer_phone = ?
        """
        sales_data = self.db.fetch_data(q_sales, (phone,))
        
        # 2. Payment Data
        q_pay = """
            SELECT date, receipt_no, 'PAYMENT', amount, 0 
            FROM due_payments WHERE customer_phone = ?
        """
        pay_data = self.db.fetch_data(q_pay, (phone,))
        
        full_history = sales_data + pay_data
        full_history.sort(key=lambda x: x[0], reverse=True)
        
        table.setRowCount(0)
        for r, (date, ref, type_, amount, bal) in enumerate(full_history):
            table.insertRow(r)
            table.setItem(r, 0, QTableWidgetItem(str(date).split('.')[0]))
            table.setItem(r, 1, QTableWidgetItem(ref))
            
            type_item = QTableWidgetItem(type_)
            if type_ == "PAYMENT":
                type_item.setForeground(Qt.GlobalColor.blue)
            else:
                type_item.setForeground(Qt.GlobalColor.green)
            table.setItem(r, 2, type_item)
            
            table.setItem(r, 3, QTableWidgetItem(f"{amount:,.2f}"))
            
            if type_ == "SALE":
                table.setItem(r, 4, QTableWidgetItem(f"{bal:,.2f}"))
            else:
                table.setItem(r, 4, QTableWidgetItem("-"))
            
            # Open Button
            if ref: # যদি রেফারেন্স নম্বর থাকে তবেই বাটন দেখাবে
                btn_open = QPushButton("📄 Open")
                btn_open.setCursor(Qt.CursorShape.PointingHandCursor)
                btn_open.clicked.connect(lambda _, doc=ref: self.open_receipt_safe(doc))
                table.setCellWidget(r, 5, btn_open)
            
        layout.addWidget(table)
        dialog.exec()

    # 🔥 নতুন নিরাপদ ফাংশন: এটা ফাইল ওপেন করবে কিন্তু ক্র্যাশ করবে না
    def open_receipt_safe(self, filename):
        try:
            # ফাইলের সঠিক পাথ বের করা
            current_dir = os.getcwd() # সফটওয়্যার যেখানে আছে
            file_path = os.path.abspath(os.path.join(current_dir, "receipts", f"{filename}.pdf"))
            
            if os.path.exists(file_path):
                # QDesktopServices ব্যবহার করা নিরাপদ
                QDesktopServices.openUrl(QUrl.fromLocalFile(file_path))
            else:
                QMessageBox.warning(self, "File Not Found", f"Receipt file missing:\n{filename}.pdf")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not open file: {e}")

    def save_customer(self):
        n, p, a = self.input_name.text(), self.input_phone.text(), self.input_address.text()
        if n and p:
            self.db.add_customer(n, p, a)
            self.load_customers()
            self.input_name.clear(); self.input_phone.clear()

    def delete_cust(self, phone):
        if QMessageBox.question(self, "Confirm", "Delete?") == QMessageBox.StandardButton.Yes:
            self.db.delete_customer(phone)
            self.load_customers()

    def showEvent(self, e):
        self.load_customers()
        super().showEvent(e)
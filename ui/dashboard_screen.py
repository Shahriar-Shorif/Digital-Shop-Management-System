from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
                             QGridLayout, QPushButton, QDateEdit, QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView)
from PyQt6.QtCore import Qt, QDate
from database.db_manager import DBManager

class DashboardScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DBManager()
        self.setup_ui()
        self.apply_filter("today") 

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)

        # === ১. টপ বার (Filter Section) ===
        filter_frame = QFrame()
        filter_frame.setStyleSheet("background-color: #2b2b40; border-radius: 10px; padding: 10px;")
        filter_layout = QHBoxLayout(filter_frame)

        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDisplayFormat("yyyy-MM-dd")
        self.date_from.setDate(QDate.currentDate())
        self.date_from.setStyleSheet("background: #3a3a50; color: white; padding: 5px; border: 1px solid #555;")

        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDisplayFormat("yyyy-MM-dd")
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setStyleSheet("background: #3a3a50; color: white; padding: 5px; border: 1px solid #555;")

        btn_filter = QPushButton("🔍 Filter")
        btn_filter.setStyleSheet("background: #3498db; color: white; font-weight: bold; padding: 6px 15px;")
        btn_filter.clicked.connect(lambda: self.apply_filter("custom"))

        # Quick Buttons
        btn_today = QPushButton("Today")
        btn_today.clicked.connect(lambda: self.apply_filter("today"))
        btn_today.setStyleSheet("background: #00d084; color: white;")

        btn_month = QPushButton("This Month")
        btn_month.clicked.connect(lambda: self.apply_filter("month"))
        btn_month.setStyleSheet("background: #f39c12; color: white;")
        
        btn_all = QPushButton("All Time")
        btn_all.clicked.connect(lambda: self.apply_filter("all"))
        btn_all.setStyleSheet("background: #9b59b6; color: white;")

        filter_layout.addWidget(QLabel("📅 From:"))
        filter_layout.addWidget(self.date_from)
        filter_layout.addWidget(QLabel("To:"))
        filter_layout.addWidget(self.date_to)
        filter_layout.addWidget(btn_filter)
        filter_layout.addStretch()
        filter_layout.addWidget(btn_today)
        filter_layout.addWidget(btn_month)
        filter_layout.addWidget(btn_all)

        main_layout.addWidget(filter_frame)

        # === ২. স্ট্যাটাস কার্ড (Cards) ===
        self.card_layout = QGridLayout()
        self.card_layout.setSpacing(20)

        self.card_sales = self.create_card("TOTAL SALES", "৳ 0.00", "#3498db")
        self.card_expense = self.create_card("TOTAL EXPENSE", "৳ 0.00", "#e74c3c")
        self.card_profit = self.create_card("NET PROFIT", "৳ 0.00", "#00d084")
        self.card_due = self.create_card("TOTAL DUE", "৳ 0.00", "#f39c12")

        self.card_layout.addWidget(self.card_sales, 0, 0)
        self.card_layout.addWidget(self.card_expense, 0, 1)
        self.card_layout.addWidget(self.card_profit, 0, 2)
        self.card_layout.addWidget(self.card_due, 0, 3)

        main_layout.addLayout(self.card_layout)

        # === ৩. নিচের অংশ (Recent Sales + Low Stock) ===
        bottom_layout = QHBoxLayout()

        # --- বাম পাশ: রিসেন্ট সেলস ---
        left_box = QVBoxLayout()
        lbl_recent = QLabel("📉 Recent Sales")
        lbl_recent.setStyleSheet("font-size: 16px; font-weight: bold; color: white;")
        left_box.addWidget(lbl_recent)

        self.table_sales = QTableWidget()
        self.table_sales.setColumnCount(4)
        self.table_sales.setHorizontalHeaderLabels(["Date", "Inv No", "Customer", "Amount"])
        self.table_sales.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table_sales.setStyleSheet("background-color: #2b2b40; border: none;")
        left_box.addWidget(self.table_sales)
        
        bottom_layout.addLayout(left_box, stretch=60) # ৬০% জায়গা নেবে

        # --- ডান পাশ: স্টক এলার্ট (🔥 নতুন) ---
        right_box = QVBoxLayout()
        lbl_stock = QLabel("⚠️ Low Stock Alert (< 5)")
        lbl_stock.setStyleSheet("font-size: 16px; font-weight: bold; color: #e74c3c;") # লাল রঙের টাইটেল
        right_box.addWidget(lbl_stock)

        self.table_stock = QTableWidget()
        self.table_stock.setColumnCount(2)
        self.table_stock.setHorizontalHeaderLabels(["Product Name", "Qty"])
        self.table_stock.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table_stock.setStyleSheet("background-color: #2b2b40; border: 1px solid #e74c3c;") # লাল বর্ডার
        right_box.addWidget(self.table_stock)

        bottom_layout.addLayout(right_box, stretch=40) # ৪০% জায়গা নেবে

        main_layout.addLayout(bottom_layout)

    def create_card(self, title, value, color):
        frame = QFrame()
        frame.setStyleSheet(f"background-color: {color}; border-radius: 10px;")
        layout = QVBoxLayout(frame)
        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("color: white; font-size: 14px; font-weight: bold;")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_val = QLabel(value)
        lbl_val.setStyleSheet("color: white; font-size: 24px; font-weight: bold;")
        lbl_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl_title)
        layout.addWidget(lbl_val)
        return frame

    def update_card_value(self, card_widget, new_value):
        layout = card_widget.layout()
        val_label = layout.itemAt(1).widget()
        val_label.setText(new_value)

    def apply_filter(self, mode):
        today = QDate.currentDate()
        start_date = ""
        end_date = ""

        if mode == "today":
            self.date_from.setDate(today)
            self.date_to.setDate(today)
            start_date = today.toString("yyyy-MM-dd")
            end_date = today.toString("yyyy-MM-dd")
        elif mode == "month":
            first_day = QDate(today.year(), today.month(), 1)
            self.date_from.setDate(first_day)
            self.date_to.setDate(today)
            start_date = first_day.toString("yyyy-MM-dd")
            end_date = today.toString("yyyy-MM-dd")
        elif mode == "custom":
            start_date = self.date_from.date().toString("yyyy-MM-dd")
            end_date = self.date_to.date().toString("yyyy-MM-dd")
        elif mode == "all":
            start_date = "2000-01-01"
            end_date = "2099-12-31"

        self.load_dashboard_data(start_date, end_date)
        self.load_low_stock() # 🔥 স্টক এলার্টও রিফ্রেশ হবে

    def load_dashboard_data(self, start_date, end_date):
        conn = self.db.get_conn()
        cursor = conn.cursor()

        # Sales & Due
        cursor.execute("SELECT SUM(total_amount), SUM(due_amount) FROM invoices WHERE date(created_at) BETWEEN ? AND ?", (start_date, end_date))
        sales_res = cursor.fetchone()
        total_sales = sales_res[0] if sales_res[0] else 0
        total_due = sales_res[1] if sales_res[1] else 0

        # Expense
        cursor.execute("SELECT SUM(amount) FROM expenses WHERE date(date) BETWEEN ? AND ?", (start_date, end_date))
        exp_res = cursor.fetchone()
        total_expense = exp_res[0] if exp_res[0] else 0

        # Profit
        query_gp = """
            SELECT SUM( (ii.subtotal) - (p.buy_price * ii.quantity) )
            FROM invoice_items ii
            JOIN products p ON ii.product_id = p.product_id
            JOIN invoices i ON ii.invoice_id = i.invoice_id
            WHERE date(i.created_at) BETWEEN ? AND ?
        """
        cursor.execute(query_gp, (start_date, end_date))
        gp_res = cursor.fetchone()
        gross_profit = gp_res[0] if gp_res[0] else 0
        net_profit = gross_profit - total_expense

        # Update Cards
        self.update_card_value(self.card_sales, f"৳ {total_sales:,.2f}")
        self.update_card_value(self.card_expense, f"৳ {total_expense:,.2f}")
        self.update_card_value(self.card_profit, f"৳ {net_profit:,.2f}")
        self.update_card_value(self.card_due, f"৳ {total_due:,.2f}")

        # Recent Sales Table
        cursor.execute("SELECT created_at, invoice_no, customer_phone, total_amount FROM invoices WHERE date(created_at) BETWEEN ? AND ? ORDER BY created_at DESC LIMIT 50", (start_date, end_date))
        rows = cursor.fetchall()
        self.table_sales.setRowCount(0)
        for r, row in enumerate(rows):
            self.table_sales.insertRow(r)
            self.table_sales.setItem(r, 0, QTableWidgetItem(str(row[0]).split()[0]))
            self.table_sales.setItem(r, 1, QTableWidgetItem(row[1]))
            self.table_sales.setItem(r, 2, QTableWidgetItem(row[2] if row[2] else "Walk-in"))
            self.table_sales.setItem(r, 3, QTableWidgetItem(f"{row[3]:,.2f}"))

        conn.close()

    def load_low_stock(self):
        """ 🔥 স্টক এলার্ট লোড করার ফাংশন """
        conn = self.db.get_conn()
        cursor = conn.cursor()
        
        # ৫ এর নিচে স্টক থাকলে আনবে
        cursor.execute("SELECT name, stock_qty FROM products WHERE stock_qty <= 5 ORDER BY stock_qty ASC")
        rows = cursor.fetchall()
        
        self.table_stock.setRowCount(0)
        for r, (name, qty) in enumerate(rows):
            self.table_stock.insertRow(r)
            self.table_stock.setItem(r, 0, QTableWidgetItem(name))
            
            qty_item = QTableWidgetItem(str(qty))
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            qty_item.setForeground(Qt.GlobalColor.red) # লাল রঙের টেক্সট
            qty_item.setBackground(Qt.GlobalColor.yellow) # হলুদ ব্যাকগ্রাউন্ড (হাইলাইট)
            
            self.table_stock.setItem(r, 1, qty_item)
            
        conn.close()

    def showEvent(self, event):
        self.apply_filter("today")
        super().showEvent(event)
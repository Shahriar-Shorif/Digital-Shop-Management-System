from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QMessageBox, QLabel, QFrame, QComboBox, QDateEdit)
from PyQt6.QtCore import Qt, QDate
from database.db_manager import DBManager

class ExpenseScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DBManager()
        self.setup_ui()
        self.apply_filter("today") # ডিফল্টভাবে আজকের খরচ দেখাবে

    def setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(20)

        # === বাম পাশ: খরচ যোগ করা (Left Side: Add Expense) ===
        left_frame = QFrame()
        left_frame.setObjectName("panelFrame")
        left_frame.setMaximumWidth(350)
        left_layout = QVBoxLayout(left_frame)
        
        title = QLabel("💸 Add New Expense")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #e74c3c; margin-bottom: 10px;")
        left_layout.addWidget(title)

        form_layout = QFormLayout()
        
        self.combo_category = QComboBox()
        self.combo_category.addItems(["Shop Rent", "Electricity Bill", "Internet/Wifi", 
                                      "Staff Salary", "Tea & Snacks", "Transport", "Repair", "Purchase/Supply", "Other"])
        self.combo_category.setStyleSheet("padding: 8px; background: #2b2b40; color: white; border: 1px solid #555;")
        
        self.input_amount = QLineEdit()
        self.input_amount.setPlaceholderText("Enter Amount")
        self.input_amount.setStyleSheet("padding: 8px; background: #2b2b40; color: white; border: 1px solid #555;")
        
        self.input_note = QLineEdit()
        self.input_note.setPlaceholderText("Short Note (Optional)")
        self.input_note.setStyleSheet("padding: 8px; background: #2b2b40; color: white; border: 1px solid #555;")

        form_layout.addRow("Category:", self.combo_category)
        form_layout.addRow("Amount (Tk):", self.input_amount)
        form_layout.addRow("Note:", self.input_note)
        
        left_layout.addLayout(form_layout)
        
        btn_save = QPushButton("💾 Save Expense")
        btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_save.setStyleSheet("background-color: #e74c3c; color: white; padding: 12px; font-weight: bold; margin-top: 10px; border-radius: 5px;")
        btn_save.clicked.connect(self.save_expense)
        left_layout.addWidget(btn_save)
        
        left_layout.addStretch()
        main_layout.addWidget(left_frame)

        # === ডান পাশ: খরচের লিস্ট ও ফিল্টার (Right Side) ===
        right_frame = QFrame()
        right_frame.setObjectName("panelFrame")
        right_layout = QVBoxLayout(right_frame)
        
        # --- ১. ফিল্টার সেকশন (Filter Section) ---
        filter_layout = QHBoxLayout()
        
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDisplayFormat("yyyy-MM-dd")
        self.date_from.setDate(QDate.currentDate())
        self.date_from.setStyleSheet("background: #3a3a50; color: white; padding: 5px;")

        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDisplayFormat("yyyy-MM-dd")
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setStyleSheet("background: #3a3a50; color: white; padding: 5px;")

        # ক্যাটাগরি ফিল্টার
        self.filter_category = QComboBox()
        self.filter_category.addItem("All Categories")
        self.filter_category.addItems(["Shop Rent", "Electricity Bill", "Internet/Wifi", 
                                      "Staff Salary", "Tea & Snacks", "Transport", "Repair", "Purchase/Supply", "Other"])
        self.filter_category.setStyleSheet("background: #3a3a50; color: white; padding: 5px;")

        btn_go = QPushButton("🔍 Go")
        btn_go.setStyleSheet("background: #3498db; color: white; font-weight: bold;")
        btn_go.clicked.connect(lambda: self.apply_filter("custom"))

        # Quick Buttons
        btn_today = QPushButton("Today")
        btn_today.setStyleSheet("background: #00d084; color: white;")
        btn_today.clicked.connect(lambda: self.apply_filter("today"))

        btn_month = QPushButton("This Month")
        btn_month.setStyleSheet("background: #f39c12; color: white;")
        btn_month.clicked.connect(lambda: self.apply_filter("month"))

        btn_all = QPushButton("All Time")
        btn_all.setStyleSheet("background: #9b59b6; color: white;")
        btn_all.clicked.connect(lambda: self.apply_filter("all"))

        filter_layout.addWidget(QLabel("From:"))
        filter_layout.addWidget(self.date_from)
        filter_layout.addWidget(QLabel("To:"))
        filter_layout.addWidget(self.date_to)
        filter_layout.addWidget(self.filter_category)
        filter_layout.addWidget(btn_go)
        filter_layout.addWidget(btn_today)
        filter_layout.addWidget(btn_month)
        filter_layout.addWidget(btn_all)

        right_layout.addLayout(filter_layout)

        # --- ২. টেবিল হেডার ---
        header_layout = QHBoxLayout()
        header_layout.addWidget(QLabel("📋 Expense History"))
        self.lbl_total_expense = QLabel("Total: ৳ 0.00")
        self.lbl_total_expense.setStyleSheet("font-weight: bold; color: #e74c3c; font-size: 18px;")
        header_layout.addWidget(self.lbl_total_expense, alignment=Qt.AlignmentFlag.AlignRight)
        right_layout.addLayout(header_layout)

        # --- ৩. টেবিল ---
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Date", "Category", "Note", "Amount", "Del"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setStyleSheet("background-color: #2b2b40; border: none; gridline-color: #444;")
        right_layout.addWidget(self.table)
        
        main_layout.addWidget(right_frame)

    # --- Functions ---

    def save_expense(self):
        category = self.combo_category.currentText()
        amount_text = self.input_amount.text().strip()
        note = self.input_note.text().strip()

        if not amount_text:
            QMessageBox.warning(self, "Error", "Amount is required!")
            return

        try:
            amount = float(amount_text)
        except ValueError:
            QMessageBox.warning(self, "Error", "Invalid Amount!")
            return

        conn = self.db.get_conn()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO expenses (category, amount, note) VALUES (?, ?, ?)", 
                       (category, amount, note))
        conn.commit()
        conn.close()

        QMessageBox.information(self, "Success", "Expense Added!")
        self.input_amount.clear()
        self.input_note.clear()
        
        # সেভ করার পর অটো রিফ্রেশ (Today মোডে)
        self.apply_filter("today")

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

        self.load_expenses(start_date, end_date)

    def load_expenses(self, start_date, end_date):
        """ তারিখ এবং ক্যাটাগরি অনুযায়ী ফিল্টার করে ডাটা আনবে """
        selected_cat = self.filter_category.currentText()
        
        conn = self.db.get_conn()
        cursor = conn.cursor()

        query = "SELECT expense_id, date, category, note, amount FROM expenses WHERE date(date) BETWEEN ? AND ?"
        params = [start_date, end_date]

        # যদি নির্দিষ্ট ক্যাটাগরি সিলেক্ট করা থাকে
        if selected_cat != "All Categories":
            query += " AND category = ?"
            params.append(selected_cat)
        
        query += " ORDER BY date DESC"

        cursor.execute(query, params)
        data = cursor.fetchall()
        conn.close()
        
        self.table.setRowCount(0)
        total_exp = 0
        
        for row, (exp_id, date, cat, note, amount) in enumerate(data):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(date).split()[0]))
            self.table.setItem(row, 1, QTableWidgetItem(cat))
            self.table.setItem(row, 2, QTableWidgetItem(note))
            self.table.setItem(row, 3, QTableWidgetItem(f"{amount:,.2f}"))
            
            btn_del = QPushButton("❌")
            btn_del.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_del.setStyleSheet("color: red; border: none; font-weight: bold;")
            btn_del.clicked.connect(lambda _, eid=exp_id: self.delete_expense(eid))
            self.table.setCellWidget(row, 4, btn_del)
            
            total_exp += amount
            
        self.lbl_total_expense.setText(f"Total: ৳ {total_exp:,.2f}")

    def delete_expense(self, exp_id):
        if QMessageBox.question(self, "Confirm", "Delete this expense?") == QMessageBox.StandardButton.Yes:
            conn = self.db.get_conn()
            conn.execute("DELETE FROM expenses WHERE expense_id=?", (exp_id,))
            conn.commit()
            conn.close()
            # বর্তমানে যে ফিল্টার আছে সেটাই রিফ্রেশ হবে
            self.apply_filter("custom")

    def showEvent(self, event):
        self.apply_filter("today")
        super().showEvent(event)
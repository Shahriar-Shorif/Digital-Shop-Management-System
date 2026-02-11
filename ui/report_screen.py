from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                             QDateEdit, QFrame, QMessageBox, QGridLayout)
from PyQt6.QtCore import Qt, QDate
from database.db_manager import DBManager
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
import os
from datetime import datetime

class ReportScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DBManager()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        # Title
        title = QLabel("📊 Business Reports & Analytics")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #00d084; margin-bottom: 10px;")
        layout.addWidget(title)

        # === Filter Section (Date Range) ===
        filter_frame = QFrame()
        filter_frame.setStyleSheet("background-color: #2b2b40; border-radius: 10px; padding: 15px;")
        filter_layout = QHBoxLayout(filter_frame)

        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDate(QDate.currentDate().addDays(-30)) # Default last 30 days
        self.date_from.setDisplayFormat("yyyy-MM-dd")
        self.date_from.setStyleSheet("padding: 8px; border: 1px solid #555; color: white;")

        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setDisplayFormat("yyyy-MM-dd")
        self.date_to.setStyleSheet("padding: 8px; border: 1px solid #555; color: white;")

        filter_layout.addWidget(QLabel("📅 From:"))
        filter_layout.addWidget(self.date_from)
        filter_layout.addWidget(QLabel("To:"))
        filter_layout.addWidget(self.date_to)
        filter_layout.addStretch()
        
        layout.addWidget(filter_frame)

        # === Report Buttons Grid ===
        grid_layout = QGridLayout()
        grid_layout.setSpacing(20)

        # 1. Sales Report Button
        btn_sales = self.create_button("📄 Sales Report", "Generate Sales History PDF")
        btn_sales.clicked.connect(self.generate_sales_report)
        grid_layout.addWidget(btn_sales, 0, 0)

        # 2. Stock Report Button
        btn_stock = self.create_button("📦 Stock Inventory", "Current Stock Value PDF")
        btn_stock.clicked.connect(self.generate_stock_report)
        grid_layout.addWidget(btn_stock, 0, 1)

        # 3. Customer Due Button
        btn_due = self.create_button("👥 Customer Due List", "Outstanding Payments PDF")
        btn_due.clicked.connect(self.generate_due_report)
        grid_layout.addWidget(btn_due, 1, 0)

        # 4. Expense Report Button
        btn_exp = self.create_button("💸 Expense Report", "Shop Expenses PDF")
        btn_exp.clicked.connect(self.generate_expense_report)
        grid_layout.addWidget(btn_exp, 1, 1)

        layout.addLayout(grid_layout)
        layout.addStretch()

    def create_button(self, text, subtext):
        btn = QPushButton(f"{text}\n{subtext}")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet("""
            QPushButton {
                background-color: #3a3a50; color: white; font-size: 16px; font-weight: bold;
                padding: 20px; border-radius: 10px; border: 2px solid #444; text-align: left;
            }
            QPushButton:hover { background-color: #3498db; border-color: #3498db; }
        """)
        return btn

    # --- PDF GENERATION LOGIC ---

    def draw_header(self, c, title):
        c.setFont("Helvetica-Bold", 18)
        c.drawString(40, 800, "My Shop Management System") # দোকানের নাম এখানে চেঞ্জ করতে পারেন
        c.setFont("Helvetica", 10)
        c.drawString(40, 785, f"Generated On: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        c.line(40, 775, 550, 775)
        
        c.setFont("Helvetica-Bold", 14)
        c.drawCentredString(300, 750, title)
        return 720 # Initial Y position

    def generate_sales_report(self):
        d_from = self.date_from.text()
        d_to = self.date_to.text()
        
        filename = f"Sales_Report_{d_from}_to_{d_to}.pdf"
        c = canvas.Canvas(filename, pagesize=A4)
        y = self.draw_header(c, f"Sales Report ({d_from} to {d_to})")

        # Table Header
        c.setFont("Helvetica-Bold", 10)
        c.drawString(40, y, "Date")
        c.drawString(120, y, "Invoice")
        c.drawString(220, y, "Customer")
        c.drawString(350, y, "Total")
        c.drawString(450, y, "Due")
        y -= 20
        c.line(40, y+15, 550, y+15)

        # Data
        conn = self.db.get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT created_at, invoice_no, customer_phone, total_amount, due_amount FROM invoices WHERE date(created_at) BETWEEN ? AND ?", (d_from, d_to))
        rows = cursor.fetchall()
        
        total_sales = 0
        c.setFont("Helvetica", 9)
        for row in rows:
            if y < 50: c.showPage(); y = 800
            
            c.drawString(40, y, str(row[0]).split()[0])
            c.drawString(120, y, str(row[1]))
            c.drawString(220, y, str(row[2]) if row[2] else "Walk-in")
            c.drawString(350, y, f"{row[3]:.2f}")
            c.drawString(450, y, f"{row[4]:.2f}")
            total_sales += row[3]
            y -= 15
        
        # Footer Total
        c.line(40, y+10, 550, y+10)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(250, y-10, f"Grand Total Sales: {total_sales:,.2f} Tk")
        
        c.save()
        self.open_pdf(filename)

    def generate_stock_report(self):
        filename = "Stock_Inventory_Report.pdf"
        c = canvas.Canvas(filename, pagesize=A4)
        y = self.draw_header(c, "Current Stock Inventory")

        c.setFont("Helvetica-Bold", 10)
        c.drawString(40, y, "Barcode")
        c.drawString(120, y, "Product Name")
        c.drawString(300, y, "Buy Price")
        c.drawString(380, y, "Sell Price")
        c.drawString(460, y, "Stock Qty")
        y -= 20
        c.line(40, y+15, 550, y+15)

        rows = self.db.fetch_data("SELECT barcode, name, buy_price, sell_price, stock_qty FROM products ORDER BY name")
        
        total_value = 0
        c.setFont("Helvetica", 9)
        for row in rows:
            if y < 50: c.showPage(); y = 800
            c.drawString(40, y, str(row[0]))
            c.drawString(120, y, str(row[1])[:35])
            c.drawString(300, y, str(row[2]))
            c.drawString(380, y, str(row[3]))
            
            qty = row[4]
            c.drawString(460, y, str(qty))
            
            total_value += (row[2] * qty) # Buy Price * Qty
            y -= 15

        c.line(40, y+10, 550, y+10)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(200, y-10, f"Total Stock Value (Buy Price): {total_value:,.2f} Tk")
        
        c.save()
        self.open_pdf(filename)

    def generate_due_report(self):
        filename = "Customer_Due_List.pdf"
        c = canvas.Canvas(filename, pagesize=A4)
        y = self.draw_header(c, "Customer Due List")

        c.setFont("Helvetica-Bold", 10)
        c.drawString(40, y, "Name")
        c.drawString(200, y, "Phone")
        c.drawString(350, y, "Address")
        c.drawString(480, y, "Total Due")
        y -= 20
        c.line(40, y+15, 550, y+15)

        rows = self.db.fetch_data("SELECT name, phone, address, total_due FROM customers WHERE total_due > 0 ORDER BY total_due DESC")
        
        total_due = 0
        c.setFont("Helvetica", 9)
        for row in rows:
            if y < 50: c.showPage(); y = 800
            c.drawString(40, y, str(row[0]))
            c.drawString(200, y, str(row[1]))
            c.drawString(350, y, str(row[2])[:20])
            c.drawString(480, y, f"{row[3]:.2f}")
            total_due += row[3]
            y -= 15

        c.line(40, y+10, 550, y+10)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(250, y-10, f"Total Market Due: {total_due:,.2f} Tk")
        
        c.save()
        self.open_pdf(filename)

    def generate_expense_report(self):
        d_from = self.date_from.text()
        d_to = self.date_to.text()
        filename = f"Expense_Report_{d_from}_{d_to}.pdf"
        
        c = canvas.Canvas(filename, pagesize=A4)
        y = self.draw_header(c, f"Expense Report ({d_from} to {d_to})")

        c.setFont("Helvetica-Bold", 10)
        c.drawString(40, y, "Date")
        c.drawString(150, y, "Category")
        c.drawString(300, y, "Note")
        c.drawString(480, y, "Amount")
        y -= 20
        c.line(40, y+15, 550, y+15)

        conn = self.db.get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT date, category, note, amount FROM expenses WHERE date(date) BETWEEN ? AND ?", (d_from, d_to))
        rows = cursor.fetchall()
        
        total_exp = 0
        c.setFont("Helvetica", 9)
        for row in rows:
            if y < 50: c.showPage(); y = 800
            c.drawString(40, y, str(row[0]).split()[0])
            c.drawString(150, y, str(row[1]))
            c.drawString(300, y, str(row[2])[:30])
            c.drawString(480, y, f"{row[3]:.2f}")
            total_exp += row[3]
            y -= 15

        c.line(40, y+10, 550, y+10)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(250, y-10, f"Total Expenses: {total_exp:,.2f} Tk")
        
        c.save()
        self.open_pdf(filename)

    def open_pdf(self, filename):
        try:
            os.startfile(filename)
            QMessageBox.information(self, "Success", f"Report Generated: {filename}")
        except:
            QMessageBox.information(self, "Success", f"Saved as {filename}")
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QMessageBox, QLabel, QFrame, QFileDialog, QGridLayout)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QIcon
from database.db_manager import DBManager
import csv
import random
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
import os
import datetime

class ProductScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DBManager()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setSpacing(15)

        # === Left Panel: Inputs & Buttons ===
        left_frame = QFrame()
        left_frame.setStyleSheet("background-color: #2b2b40; border-radius: 10px;")
        left_frame.setMaximumWidth(380)
        left_layout = QVBoxLayout(left_frame)
        
        # Title
        title = QLabel("📦 Product Entry")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #00d084; margin-bottom: 10px;")
        left_layout.addWidget(title)

        # Form Inputs
        self.input_barcode = QLineEdit()
        self.input_barcode.setPlaceholderText("Scan / Type Barcode")
        self.input_barcode.setStyleSheet("padding: 10px; border: 1px solid #555; background: #3a3a50; color: white;")
        
        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("Product Name")
        self.input_name.setStyleSheet("padding: 10px; border: 1px solid #555; background: #3a3a50; color: white;")
        
        self.input_buy = QLineEdit()
        self.input_buy.setPlaceholderText("0.00")
        self.input_buy.setStyleSheet("padding: 10px; border: 1px solid #555; background: #3a3a50; color: white;")
        
        self.input_sell = QLineEdit()
        self.input_sell.setPlaceholderText("0.00")
        self.input_sell.setStyleSheet("padding: 10px; border: 1px solid #555; background: #3a3a50; color: white;")
        
        self.input_stock = QLineEdit()
        self.input_stock.setPlaceholderText("0")
        self.input_stock.setStyleSheet("padding: 10px; border: 1px solid #555; background: #3a3a50; color: white;")

        form = QFormLayout()
        form.addRow("Barcode:", self.input_barcode)
        form.addRow("Name:", self.input_name)
        form.addRow("Buy Price:", self.input_buy)
        form.addRow("Sell Price:", self.input_sell)
        form.addRow("Stock:", self.input_stock)
        left_layout.addLayout(form)
        
        left_layout.addSpacing(10)

        # === Action Buttons Grid (Like your Screenshot) ===
        btn_grid = QGridLayout()
        btn_grid.setSpacing(10)

        # 1. Save
        btn_save = QPushButton("💾 Save")
        btn_save.clicked.connect(self.save_product)
        btn_save.setStyleSheet("background-color: #00d084; color: white; font-weight: bold; padding: 12px; border-radius: 5px;")
        btn_grid.addWidget(btn_save, 0, 0)

        # 2. Refresh / Clear
        btn_refresh = QPushButton("🔄 Refresh")
        btn_refresh.clicked.connect(self.clear_inputs)
        btn_refresh.setStyleSheet("background-color: #1abc9c; color: white; font-weight: bold; padding: 12px; border-radius: 5px;")
        btn_grid.addWidget(btn_refresh, 0, 1)

        # 3. Import CSV
        btn_csv = QPushButton("📂 Import CSV")
        btn_csv.clicked.connect(self.import_csv)
        btn_csv.setStyleSheet("background-color: #f39c12; color: white; font-weight: bold; padding: 12px; border-radius: 5px;")
        btn_grid.addWidget(btn_csv, 1, 0)

        # 4. Auto Barcode
        btn_auto = QPushButton("⚡ Auto Barcode")
        btn_auto.clicked.connect(self.generate_auto_barcode)
        btn_auto.setStyleSheet("background-color: #e67e22; color: white; font-weight: bold; padding: 12px; border-radius: 5px;")
        btn_grid.addWidget(btn_auto, 1, 1)

        # 5. Print Selected
        btn_print_sel = QPushButton("✅ Print Label")
        btn_print_sel.clicked.connect(self.print_selected_label)
        btn_print_sel.setStyleSheet("background-color: #3498db; color: white; font-weight: bold; padding: 12px; border-radius: 5px;")
        btn_grid.addWidget(btn_print_sel, 2, 0)

        # 6. Print Catalog
        btn_catalog = QPushButton("🖨️ Print Catalog")
        btn_catalog.clicked.connect(self.print_catalog)
        btn_catalog.setStyleSheet("background-color: #9b59b6; color: white; font-weight: bold; padding: 12px; border-radius: 5px;")
        btn_grid.addWidget(btn_catalog, 2, 1)

        left_layout.addLayout(btn_grid)
        left_layout.addStretch()
        layout.addWidget(left_frame)

        # === Right Panel: Table List ===
        right_frame = QFrame()
        right_frame.setStyleSheet("background-color: #2b2b40; border-radius: 10px;")
        right_layout = QVBoxLayout(right_frame)
        
        # Search & Header
        header_layout = QHBoxLayout()
        header_layout.addWidget(QLabel("📋 Product List"))
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("🔍 Search Product...")
        self.search_bar.setStyleSheet("padding: 5px; border: 1px solid #555; background: #3a3a50; color: white;")
        self.search_bar.textChanged.connect(self.load_data)
        header_layout.addWidget(self.search_bar)
        right_layout.addLayout(header_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7) # Added Status Column
        self.table.setHorizontalHeaderLabels(["Barcode", "Name", "Buy", "Sell", "Stock", "Status", "Action"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setStyleSheet("background-color: #2b2b40; border: none; gridline-color: #444; color: white;")
        right_layout.addWidget(self.table)
        
        layout.addWidget(right_frame)

    # --- Functions ---

    def generate_auto_barcode(self):
        """ অটোমেটিক ৮ ডিজিটের বারকোড জেনারেট করবে """
        code = str(random.randint(10000000, 99999999))
        self.input_barcode.setText(code)

    def save_product(self):
        code = self.input_barcode.text().strip()
        name = self.input_name.text().strip()
        
        if not code or not name:
            QMessageBox.warning(self, "Error", "Barcode & Name required!")
            return

        try:
            buy = float(self.input_buy.text()) if self.input_buy.text() else 0.0
            sell = float(self.input_sell.text()) if self.input_sell.text() else 0.0
            stock = int(self.input_stock.text()) if self.input_stock.text() else 0
        except:
            QMessageBox.warning(self, "Error", "Invalid numbers!")
            return

        conn = self.db.get_conn()
        cursor = conn.cursor()
        
        # Check Existing
        cursor.execute("SELECT product_id FROM products WHERE barcode=?", (code,))
        exist = cursor.fetchone()

        if exist:
            cursor.execute("UPDATE products SET name=?, buy_price=?, sell_price=?, stock_qty=? WHERE barcode=?",
                         (name, buy, sell, stock, code))
            msg = "Updated"
        else:
            cursor.execute("INSERT INTO products (barcode, name, buy_price, sell_price, stock_qty) VALUES (?,?,?,?,?)",
                         (code, name, buy, sell, stock))
            msg = "Added"
        
        conn.commit()
        conn.close()
        QMessageBox.information(self, "Success", f"Product {msg}!")
        self.clear_inputs()
        self.load_data()

    def load_data(self):
        search = self.search_bar.text().strip()
        query = "SELECT barcode, name, buy_price, sell_price, stock_qty FROM products"
        if search:
            query += f" WHERE name LIKE '%{search}%' OR barcode LIKE '%{search}%'"
        
        # কম স্টক আগে দেখাবে
        query += " ORDER BY stock_qty ASC" 
        
        data = self.db.fetch_data(query)
        self.table.setRowCount(0)
        
        for row, (code, name, buy, sell, stock) in enumerate(data):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(code))
            self.table.setItem(row, 1, QTableWidgetItem(name))
            self.table.setItem(row, 2, QTableWidgetItem(str(buy)))
            self.table.setItem(row, 3, QTableWidgetItem(str(sell)))
            
            # Stock Item (With Red/Green Logic)
            stock_item = QTableWidgetItem(str(stock))
            stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Status Item
            status_item = QTableWidgetItem()
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            if stock <= 5:
                # 🔴 Low Stock
                stock_item.setBackground(QColor("#e74c3c")) # Red bg
                stock_item.setForeground(QColor("white"))
                
                status_item.setText("⚠️ Low")
                status_item.setForeground(QColor("#e74c3c"))
            else:
                # 🟢 Ready
                status_item.setText("✅ Ready")
                status_item.setForeground(QColor("#2ecc71"))
            
            self.table.setItem(row, 4, stock_item)
            self.table.setItem(row, 5, status_item)

            # Delete Action
            btn_del = QPushButton("❌")
            btn_del.setStyleSheet("color: red; border: none; font-weight: bold;")
            btn_del.clicked.connect(lambda _, c=code: self.delete_product(c))
            self.table.setCellWidget(row, 6, btn_del)

    def import_csv(self):
        """ CSV ফাইল থেকে বাল্ক ইম্পোর্ট """
        file_path, _ = QFileDialog.getOpenFileName(self, "Open CSV", "", "CSV Files (*.csv)")
        if file_path:
            try:
                count = 0
                conn = self.db.get_conn()
                with open(file_path, newline='', encoding='utf-8') as csvfile:
                    reader = csv.reader(csvfile)
                    next(reader, None) # Skip Header
                    for row in reader:
                        if len(row) >= 5:
                            # Format: Barcode, Name, Buy, Sell, Stock
                            try:
                                conn.execute("INSERT OR IGNORE INTO products (barcode, name, buy_price, sell_price, stock_qty) VALUES (?,?,?,?,?)",
                                             (row[0], row[1], float(row[2]), float(row[3]), int(row[4])))
                                count += 1
                            except: pass
                conn.commit()
                conn.close()
                QMessageBox.information(self, "Success", f"Imported {count} products!")
                self.load_data()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to import: {e}")

    def print_catalog(self):
        """ সব প্রোডাক্টের পিডিএফ ক্যাটালগ বানাবে """
        filename = "Product_Catalog.pdf"
        c = canvas.Canvas(filename, pagesize=A4)
        width, height = A4
        y = height - 50
        
        c.setFont("Helvetica-Bold", 16)
        c.drawString(200, y, "Product Catalog / Stock List")
        y -= 30
        c.setFont("Helvetica-Bold", 10)
        c.drawString(30, y, "Barcode")
        c.drawString(130, y, "Product Name")
        c.drawString(350, y, "Price")
        c.drawString(450, y, "Stock")
        y -= 10
        c.line(30, y, 550, y)
        y -= 20
        c.setFont("Helvetica", 10)
        
        data = self.db.fetch_data("SELECT barcode, name, sell_price, stock_qty FROM products")
        for code, name, price, stock in data:
            if y < 50:
                c.showPage()
                y = height - 50
            c.drawString(30, y, str(code))
            c.drawString(130, y, str(name)[:40])
            c.drawString(350, y, str(price))
            c.drawString(450, y, str(stock))
            y -= 20
            
        c.save()
        try: os.startfile(filename)
        except: pass

    def print_selected_label(self):
        """ সিলেক্ট করা রো-এর জন্য বারকোড লেবেল বানাবে """
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Warning", "Select a product from table first!")
            return
            
        name = self.table.item(row, 1).text()
        code = self.table.item(row, 0).text()
        price = self.table.item(row, 3).text()
        
        filename = f"Label_{code}.pdf"
        c = canvas.Canvas(filename, pagesize=(50*mm, 30*mm)) # Small Label Size
        
        c.setFont("Helvetica-Bold", 10)
        c.drawCentredString(25*mm, 22*mm, name[:15])
        c.setFont("Helvetica", 8)
        c.drawCentredString(25*mm, 15*mm, f"Price: {price} Tk")
        c.setFont("Courier-Bold", 12)
        c.drawCentredString(25*mm, 8*mm, code) # Fake Barcode (Text)
        
        c.save()
        try: os.startfile(filename)
        except: pass

    def clear_inputs(self):
        self.input_barcode.clear()
        self.input_name.clear()
        self.input_buy.clear()
        self.input_sell.clear()
        self.input_stock.clear()
    
    def delete_product(self, code):
        if QMessageBox.question(self, "Confirm", "Delete?") == QMessageBox.StandardButton.Yes:
            conn = self.db.get_conn()
            conn.execute("DELETE FROM products WHERE barcode=?", (code,))
            conn.commit()
            conn.close()
            self.load_data()

    def showEvent(self, event):
        self.load_data()
        super().showEvent(event)
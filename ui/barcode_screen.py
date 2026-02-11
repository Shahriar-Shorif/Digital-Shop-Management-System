from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QMessageBox, QLabel, QFrame, QSpinBox)
from PyQt6.QtCore import Qt
from database.db_manager import DBManager
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.graphics.barcode import code128
from reportlab.graphics import renderPDF
import os
from datetime import datetime

class BarcodeScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DBManager()
        self.print_queue = [] # প্রিন্ট করার জন্য পণ্যের লিস্ট
        self.setup_ui()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setSpacing(20)

        # === Left Side: Search & Add ===
        left_frame = QFrame()
        left_frame.setStyleSheet("background-color: #2b2b40; border-radius: 10px;")
        left_frame.setMaximumWidth(400)
        left_layout = QVBoxLayout(left_frame)
        
        lbl_title = QLabel("🏷️ Barcode Generator")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: bold; color: #00d084; margin-bottom: 10px;")
        left_layout.addWidget(lbl_title)

        # Search Input
        self.input_search = QLineEdit()
        self.input_search.setPlaceholderText("Scan Barcode / Search Name...")
        self.input_search.setStyleSheet("padding: 10px; border: 1px solid #555; background: #3a3a50; color: white;")
        self.input_search.returnPressed.connect(self.search_product)
        left_layout.addWidget(QLabel("1. Search Product:"))
        left_layout.addWidget(self.input_search)

        # Product Info Display
        self.lbl_prod_info = QLabel("Product: None")
        self.lbl_prod_info.setStyleSheet("color: #f39c12; font-weight: bold; font-size: 14px; margin-top: 5px;")
        left_layout.addWidget(self.lbl_prod_info)

        # Quantity Input
        left_layout.addWidget(QLabel("2. Label Quantity:"))
        self.spin_qty = QSpinBox()
        self.spin_qty.setRange(1, 100)
        self.spin_qty.setValue(1)
        self.spin_qty.setStyleSheet("padding: 8px; background: #3a3a50; color: white;")
        left_layout.addWidget(self.spin_qty)

        # Add Button
        btn_add = QPushButton("⬇️ Add to Print Queue")
        btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_add.setStyleSheet("background-color: #3498db; color: white; padding: 12px; font-weight: bold; margin-top: 10px;")
        btn_add.clicked.connect(self.add_to_queue)
        left_layout.addWidget(btn_add)

        left_layout.addStretch()
        layout.addWidget(left_frame)

        # === Right Side: Print Queue ===
        right_frame = QFrame()
        right_frame.setStyleSheet("background-color: #2b2b40; border-radius: 10px;")
        right_layout = QVBoxLayout(right_frame)
        
        right_layout.addWidget(QLabel("📋 Label Print Queue"))

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Barcode", "Name", "Price", "Qty", "Action"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setStyleSheet("background-color: #2b2b40; border: none; gridline-color: #444; color: white;")
        right_layout.addWidget(self.table)

        # Print Button
        btn_print = QPushButton("🖨️ Generate Barcode PDF (A4)")
        btn_print.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_print.setStyleSheet("background-color: #e74c3c; color: white; padding: 15px; font-size: 16px; font-weight: bold;")
        btn_print.clicked.connect(self.generate_pdf)
        right_layout.addWidget(btn_print)
        
        layout.addWidget(right_frame)

    # --- Logic ---

    def search_product(self):
        text = self.input_search.text().strip()
        if not text: return
        
        res = self.db.fetch_data("SELECT barcode, name, sell_price FROM products WHERE barcode=? OR name LIKE ?", (text, f"%{text}%"))
        if res:
            self.curr_prod = res[0] # (barcode, name, price)
            self.lbl_prod_info.setText(f"Selected: {res[0][1]} ({res[0][2]} Tk)")
            self.spin_qty.setFocus()
            self.spin_qty.selectAll()
        else:
            self.lbl_prod_info.setText("❌ Product Not Found")
            self.curr_prod = None

    def add_to_queue(self):
        if not hasattr(self, 'curr_prod') or not self.curr_prod:
            QMessageBox.warning(self, "Error", "Search and select a product first!")
            return
        
        qty = self.spin_qty.value()
        barcode, name, price = self.curr_prod
        
        # Add to list
        self.print_queue.append({"code": barcode, "name": name, "price": price, "qty": qty})
        self.update_table()
        
        # Reset input
        self.input_search.clear()
        self.input_search.setFocus()
        self.lbl_prod_info.setText("Product: None")
        self.spin_qty.setValue(1)

    def update_table(self):
        self.table.setRowCount(0)
        for r, item in enumerate(self.print_queue):
            self.table.insertRow(r)
            self.table.setItem(r, 0, QTableWidgetItem(item['code']))
            self.table.setItem(r, 1, QTableWidgetItem(item['name']))
            self.table.setItem(r, 2, QTableWidgetItem(str(item['price'])))
            self.table.setItem(r, 3, QTableWidgetItem(str(item['qty'])))
            
            btn_del = QPushButton("❌")
            btn_del.setStyleSheet("color: red; border: none; font-weight: bold;")
            btn_del.clicked.connect(lambda _, x=r: self.remove_item(x))
            self.table.setCellWidget(r, 4, btn_del)

    def remove_item(self, idx):
        del self.print_queue[idx]
        self.update_table()

    def generate_pdf(self):
        if not self.print_queue:
            QMessageBox.warning(self, "Empty", "Add items to queue first!")
            return

        filename = f"Barcodes_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
        c = canvas.Canvas(filename, pagesize=A4)
        width, height = A4
        
        # Sticker Layout Settings (A4 Page Grid)
        cols = 3          # 3 columns per page
        rows = 8          # 8 rows per page
        margin_x = 10 * mm
        margin_y = 10 * mm
        
        col_width = (width - 2*margin_x) / cols
        row_height = (height - 2*margin_y) / rows
        
        # Variables to track position
        curr_col = 0
        curr_row = rows - 1 # Start from top
        
        # Loop through queue
        for item in self.print_queue:
            qty = item['qty']
            for _ in range(qty):
                # Calculate X, Y position
                x = margin_x + (curr_col * col_width)
                y = margin_y + (curr_row * row_height)
                
                # Draw Box (Optional, helps in cutting)
                c.setLineWidth(0.5)
                c.setStrokeColorRGB(0.8, 0.8, 0.8)
                c.rect(x + 2*mm, y + 2*mm, col_width - 4*mm, row_height - 4*mm)
                
                # Draw Content
                center_x = x + (col_width / 2)
                
                # 1. Shop Name / Title
                c.setFillColorRGB(0, 0, 0)
                c.setFont("Helvetica-Bold", 8)
                c.drawCentredString(center_x, y + row_height - 8*mm, "My Shop Name") 
                
                # 2. Product Name
                c.setFont("Helvetica", 10)
                c.drawCentredString(center_x, y + row_height - 13*mm, item['name'][:20]) # Limit chars
                
                # 3. Barcode
                try:
                    # Generate Barcode Graphic
                    barcode_draw = code128.Code128(item['code'], barHeight=10*mm, barWidth=1.2)
                    # Draw on Canvas
                    barcode_draw.drawOn(c, center_x - (barcode_draw.width / 2), y + 15*mm)
                except:
                    c.drawString(center_x, y + 15*mm, item['code']) # Fallback text

                # 4. Price
                c.setFont("Helvetica-Bold", 12)
                c.drawCentredString(center_x, y + 8*mm, f"Price: {item['price']} Tk")

                # Move to next slot
                curr_col += 1
                if curr_col >= cols:
                    curr_col = 0
                    curr_row -= 1
                    
                # New Page Check
                if curr_row < 0:
                    c.showPage()
                    curr_col = 0
                    curr_row = rows - 1

        c.save()
        
        try:
            os.startfile(filename)
            self.print_queue = [] # Clear queue after print
            self.update_table()
        except:
            QMessageBox.information(self, "Success", f"Saved as {filename}")
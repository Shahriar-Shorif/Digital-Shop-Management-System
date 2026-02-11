import os
import json
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from datetime import datetime

class ReceiptGenerator:
    SAVE_DIR = "receipts"
    CONFIG_FILE = "config.json"

    @staticmethod
    def get_shop_info():
        default_info = {
            "name": "My Digital Shop",
            "address": "Dhaka, Bangladesh",
            "phone": "+8801700000000"
        }
        if os.path.exists(ReceiptGenerator.CONFIG_FILE):
            try:
                with open(ReceiptGenerator.CONFIG_FILE, "r") as f:
                    data = json.load(f)
                    if data.get("name"): default_info["name"] = data["name"]
                    if data.get("address"): default_info["address"] = data["address"]
                    if data.get("phone"): default_info["phone"] = data["phone"]
            except: pass
        return default_info

    # ১. সাধারণ বিক্রির রসিদ (Sales Invoice)
    @staticmethod
    def generate(invoice_no, cart_items, total_amount, customer_info=None, payment_method="Cash", paid_amount=0, due_amount=0):
        if not os.path.exists(ReceiptGenerator.SAVE_DIR):
            os.makedirs(ReceiptGenerator.SAVE_DIR)

        filename = os.path.join(ReceiptGenerator.SAVE_DIR, f"{invoice_no}.pdf")
        shop_info = ReceiptGenerator.get_shop_info()

        base_height = 140 * mm 
        item_height = len(cart_items) * 10 * mm
        page_width = 80 * mm
        page_height = base_height + item_height

        c = canvas.Canvas(filename, pagesize=(page_width, page_height))
        y = page_height - 10 * mm
        left = 5 * mm
        
        # Shop Info
        c.setFont("Helvetica-Bold", 14)
        c.drawCentredString(page_width/2, y, shop_info["name"])
        y -= 6 * mm
        c.setFont("Helvetica", 9)
        c.drawCentredString(page_width/2, y, shop_info["address"])
        y -= 5 * mm
        c.setFont("Helvetica", 8)
        c.drawCentredString(page_width/2, y, f"Hotline: {shop_info['phone']}")
        y -= 10 * mm
        
        # Invoice Info
        c.drawString(left, y, f"Inv: {invoice_no}")
        y -= 4 * mm
        c.drawString(left, y, f"Date: {datetime.now().strftime('%d-%m-%y %I:%M %p')}")
        y -= 4 * mm
        c.setFont("Helvetica-Bold", 9)
        c.drawString(left, y, f"Method: {payment_method}")
        c.setFont("Helvetica", 8)
        y -= 6 * mm
        
        # Customer Info
        if customer_info:
            c.setFont("Helvetica-Bold", 8)
            c.drawString(left, y, f"Customer: {customer_info['name']}")
            y -= 4 * mm
            if customer_info['phone'] != "00000000000":
                c.setFont("Helvetica", 8)
                c.drawString(left, y, f"Phone: {customer_info['phone']}")
                y -= 5 * mm
        
        c.setDash(1, 2)
        c.line(left, y, page_width-left, y)
        y -= 5 * mm
        
        # Items
        c.setFont("Helvetica-Bold", 8)
        c.drawString(left, y, "Item")
        c.drawString(45*mm, y, "Qty")
        c.drawString(55*mm, y, "Price")
        c.drawRightString(page_width-left, y, "Total")
        y -= 5 * mm
        c.line(left, y, page_width-left, y)
        y -= 6 * mm
        
        c.setFont("Helvetica", 8)
        for item in cart_items:
            name = item['name'][:15]
            c.drawString(left, y, name)
            c.drawString(46*mm, y, str(item['qty']))
            c.drawString(56*mm, y, f"{item['price']:.0f}")
            c.drawRightString(page_width-left, y, f"{item['total']:.0f}")
            y -= 5 * mm
            
        c.line(left, y, page_width-left, y)
        y -= 6 * mm
        
        # Calculation
        c.setFont("Helvetica-Bold", 11)
        c.drawString(left, y, "TOTAL:")
        c.drawRightString(page_width-left, y, f"Tk {total_amount:,.2f}")
        y -= 6 * mm
        
        c.setFont("Helvetica", 10)
        c.drawString(left, y, "PAID:")
        c.drawRightString(page_width-left, y, f"Tk {paid_amount:,.2f}")
        y -= 6 * mm
        
        if due_amount > 0:
            c.setFont("Helvetica-Bold", 10)
            c.drawString(left, y, "DUE / BAKI:")
            c.drawRightString(page_width-left, y, f"Tk {due_amount:,.2f}")
        else:
            c.setFont("Helvetica", 10)
            c.drawString(left, y, "CHANGE:")
            change = paid_amount - total_amount
            c.drawRightString(page_width-left, y, f"Tk {change:,.2f}")

        y -= 15 * mm
        c.setFont("Helvetica-Oblique", 8)
        c.drawCentredString(page_width/2, y, "Thank you! Please come again.")
        
        c.save()
        try: os.startfile(filename)
        except: pass

    # 🔥 ২. বাকির টাকা জমার রসিদ (Money Receipt) - নতুন ফিচার
    @staticmethod
    def generate_due_receipt(customer_name, customer_phone, paid_amount, new_due_balance):
        if not os.path.exists(ReceiptGenerator.SAVE_DIR):
            os.makedirs(ReceiptGenerator.SAVE_DIR)

        receipt_no = f"MR-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        filename = os.path.join(ReceiptGenerator.SAVE_DIR, f"{receipt_no}.pdf")
        shop_info = ReceiptGenerator.get_shop_info()

        page_width = 80 * mm
        page_height = 120 * mm 

        c = canvas.Canvas(filename, pagesize=(page_width, page_height))
        y = page_height - 10 * mm
        left = 5 * mm
        
        # Header
        c.setFont("Helvetica-Bold", 14)
        c.drawCentredString(page_width/2, y, shop_info["name"])
        y -= 6 * mm
        c.setFont("Helvetica", 9)
        c.drawCentredString(page_width/2, y, shop_info["address"])
        y -= 10 * mm
        
        # Title
        c.setFont("Helvetica-Bold", 12)
        c.drawCentredString(page_width/2, y, "MONEY RECEIPT")
        y -= 6 * mm
        
        c.setFont("Helvetica", 9)
        c.drawString(left, y, f"Receipt No: {receipt_no}")
        y -= 5 * mm
        c.drawString(left, y, f"Date: {datetime.now().strftime('%d-%m-%y %I:%M %p')}")
        y -= 8 * mm

        c.setDash(1, 2)
        c.line(left, y, page_width-left, y)
        y -= 8 * mm
        
        # Details
        c.setFont("Helvetica", 10)
        c.drawString(left, y, f"Received From: {customer_name}")
        y -= 6 * mm
        c.drawString(left, y, f"Phone: {customer_phone}")
        y -= 10 * mm
        
        c.setFont("Helvetica-Bold", 12)
        c.drawString(left, y, "AMOUNT PAID:")
        c.drawRightString(page_width-left, y, f"Tk {paid_amount:,.2f}")
        y -= 8 * mm
        
        c.setFont("Helvetica", 10)
        c.drawString(left, y, "Remaining Due:")
        c.drawRightString(page_width-left, y, f"Tk {new_due_balance:,.2f}")
        y -= 10 * mm
        
        c.setDash(1, 2)
        c.line(left, y, page_width-left, y)
        y -= 10 * mm
        
        c.setFont("Helvetica-Oblique", 8)
        c.drawCentredString(page_width/2, y, "Payment Received with Thanks")
        
        c.save()
        try: os.startfile(filename)
        except: pass
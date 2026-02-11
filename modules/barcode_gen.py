# modules/barcode_gen.py
import os
from barcode import Code128
from barcode.writer import ImageWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm

class BarcodeGenerator:
    SAVE_DIR = os.path.join("assets", "barcodes")

    @staticmethod
    def ensure_dir():
        if not os.path.exists(BarcodeGenerator.SAVE_DIR):
            os.makedirs(BarcodeGenerator.SAVE_DIR)

    @staticmethod
    def generate(code_text):
        """Generates barcode image and saves it"""
        BarcodeGenerator.ensure_dir()
        try:
            rv = Code128(code_text, writer=ImageWriter())
            filename = os.path.join(BarcodeGenerator.SAVE_DIR, code_text)
            rv.save(filename) # extension .png auto added
            return f"{filename}.png"
        except Exception as e:
            print(f"Barcode Error: {e}")
            return None

    @staticmethod
    def generate_single_pdf(code_text):
        """Generates a single barcode PDF for printing"""
        BarcodeGenerator.ensure_dir()
        image_path = f"{BarcodeGenerator.SAVE_DIR}/{code_text}.png"
        
        if not os.path.exists(image_path):
            BarcodeGenerator.generate(code_text)

        pdf_path = os.path.join(BarcodeGenerator.SAVE_DIR, f"{code_text}.pdf")
        
        try:
            c = canvas.Canvas(pdf_path, pagesize=A4)
            # Draw Single Barcode
            c.drawImage(image_path, 10*mm, 270*mm, width=50*mm, height=25*mm)
            c.setFont("Helvetica", 10)
            c.drawString(15*mm, 265*mm, f"Item: {code_text}")
            c.save()
            os.startfile(pdf_path)
            return True
        except Exception as e:
            print(f"PDF Error: {e}")
            return False

    @staticmethod
    def generate_catalog_pdf(product_list):
        """
        Sob product er barcode niye ekta catalog PDF banabe.
        product_list format: [(barcode, name, price), ...]
        """
        BarcodeGenerator.ensure_dir()
        pdf_path = os.path.join(BarcodeGenerator.SAVE_DIR, "All_Barcodes.pdf")

        try:
            c = canvas.Canvas(pdf_path, pagesize=A4)
            width, height = A4
            
            # Settings for Grid Layout (3 columns, multiple rows)
            col_width = 65 * mm
            row_height = 40 * mm
            x_start = 10 * mm
            y_start = height - 50 * mm
            
            x = x_start
            y = y_start
            
            c.setFont("Helvetica-Bold", 16)
            c.drawString(x_start, height - 20*mm, "Product Barcode Catalog")
            
            count = 0

            for barcode, name, price in product_list:
                # Image path check
                img_path = f"{BarcodeGenerator.SAVE_DIR}/{barcode}.png"
                if not os.path.exists(img_path):
                    BarcodeGenerator.generate(barcode)

                # Draw Barcode Image
                c.drawImage(img_path, x, y, width=50*mm, height=25*mm)
                
                # Draw Text (Name & Price)
                c.setFont("Helvetica", 9)
                # Naam beshi boro hole kete deya
                display_name = (name[:20] + '..') if len(name) > 20 else name
                c.drawString(x + 5*mm, y - 5*mm, f"{display_name}")
                c.setFont("Helvetica-Bold", 10)
                c.drawString(x + 5*mm, y - 10*mm, f"Price: {price}")

                # Grid Logic (Position Update)
                count += 1
                if count % 3 == 0:  # 3ta column sesh hole niche jabe
                    x = x_start
                    y -= row_height
                else:
                    x += col_width
                
                # Page shesh hole notun page
                if y < 20 * mm:
                    c.showPage()
                    y = y_start
                    x = x_start

            c.save()
            os.startfile(pdf_path) # Auto open PDF
            return True
        except Exception as e:
            print(f"Catalog PDF Error: {e}")
            return False
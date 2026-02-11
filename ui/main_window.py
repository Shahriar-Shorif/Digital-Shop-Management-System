from PyQt6.QtWidgets import (QMainWindow, QTabWidget, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QMessageBox, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal
from ui.dashboard_screen import DashboardScreen
from ui.pos_screen import POSScreen
from ui.product_screen import ProductScreen
from ui.settings_screen import SettingsScreen
from ui.customer_screen import CustomerScreen
from ui.expense_screen import ExpenseScreen
from ui.return_screen import ReturnScreen
from ui.supplier_screen import SupplierScreen
from ui.report_screen import ReportScreen
from ui.barcode_screen import BarcodeScreen

class MainWindow(QMainWindow):
    # লগআউট সিগন্যাল (main.py তে রিসিভ করার জন্য)
    logout_signal = pyqtSignal()

    def __init__(self, user_role):
        super().__init__()
        self.user_role = user_role
        self.setWindowTitle(f"Digital Shop Management System - {self.user_role.upper()}")
        self.setGeometry(50, 50, 1280, 720)

        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        self.main_layout = QVBoxLayout(main_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.setup_top_bar()

        self.tabs = QTabWidget()
        self.apply_tab_styles()
        self.setup_tabs() # এখানে রোল অনুযায়ী ট্যাব লোড হবে
        
        self.main_layout.addWidget(self.tabs)

    def setup_top_bar(self):
        top_bar = QFrame()
        top_bar.setStyleSheet("background-color: #1e1e2d; border-bottom: 2px solid #00d084;")
        top_bar.setFixedHeight(60)
        
        layout = QHBoxLayout(top_bar)
        layout.setContentsMargins(20, 0, 20, 0)
        
        lbl_app_name = QLabel("🏪 Digital Shop Manager")
        lbl_app_name.setStyleSheet("color: white; font-size: 18px; font-weight: bold;")
        layout.addWidget(lbl_app_name)
        
        layout.addStretch()
        
        # ইউজার রোল দেখাবে
        role_color = "#e74c3c" if self.user_role == 'admin' else "#f1c40f"
        lbl_user = QLabel(f"👤 Logged in as: {self.user_role.upper()}")
        lbl_user.setStyleSheet(f"color: {role_color}; font-size: 14px; font-weight: bold; margin-right: 20px;")
        layout.addWidget(lbl_user)
        
        btn_logout = QPushButton("🔴 Logout")
        btn_logout.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_logout.setStyleSheet("background-color: #c0392b; color: white; padding: 8px 15px; border-radius: 5px; font-weight: bold;")
        btn_logout.clicked.connect(self.logout)
        layout.addWidget(btn_logout)
        
        self.main_layout.addWidget(top_bar)

    def setup_tabs(self):
        """ রোল অনুযায়ী ট্যাব লোড করার লজিক """
        
        # === ১. সবার জন্য ট্যাব (Common Tabs) ===
        # POS (বিক্রি করা সবার কাজ)
        self.pos_tab = POSScreen()
        self.tabs.addTab(self.pos_tab, "🛒 POS Terminal")

        # Customers (কাস্টমার ডিউ দেখা সবার দরকার হতে পারে)
        self.cust_tab = CustomerScreen()
        self.tabs.addTab(self.cust_tab, "👥 Customers")

        # Returns (পণ্য ফেরত নেওয়া স্টাফরাও করতে পারে)
        self.return_tab = ReturnScreen()
        self.tabs.addTab(self.return_tab, "🔄 Return")

        # === ২. শুধুমাত্র এডমিনের জন্য ট্যাব (Admin Only) ===
        if self.user_role == 'admin':
            # Dashboard (লাভ-ক্ষতি শুধু মালিক দেখবে)
            self.dashboard_tab = DashboardScreen()
            self.tabs.insertTab(0, self.dashboard_tab, "🏠 Dashboard") # শুরুতে যোগ হবে

            # 🔥 BARCODE (NEW TAB) - Products এর পরে দিলে ভালো হবে
            self.barcode_tab = BarcodeScreen()
            self.tabs.addTab(self.barcode_tab, "🏷️ Barcode Print")

            # 🔥 REPORTS (NEW TAB) - ড্যাশবোর্ডের পরেই দিলে ভালো লাগবে
            self.report_tab = ReportScreen()
            self.tabs.insertTab(1, self.report_tab, "📊 Reports")

            # Products (স্টক এডিট/ডিলিট শুধু এডমিন করবে)
            self.prod_tab = ProductScreen()
            self.tabs.addTab(self.prod_tab, "📦 Products & Stock")

            # Expenses (দোকানের খরচ)
            self.exp_tab = ExpenseScreen()
            self.tabs.addTab(self.exp_tab, "💸 Expenses")

            # Suppliers (মহাজনের হিসাব)
            self.sup_tab = SupplierScreen()
            self.tabs.addTab(self.sup_tab, "🚚 Suppliers")

            # Settings (পাসওয়ার্ড ও ব্যাকআপ)
            self.settings_tab = SettingsScreen()
            self.tabs.addTab(self.settings_tab, "⚙️ Settings")

    def logout(self):
        confirm = QMessageBox.question(self, "Logout", "Are you sure you want to logout?", 
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if confirm == QMessageBox.StandardButton.Yes:
            self.close()
            self.logout_signal.emit() # main.py কে সিগন্যাল পাঠাবে

    def apply_tab_styles(self):
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #444; background: #2b2b40; }
            QTabBar::tab { background: #2b2b40; color: white; padding: 12px 25px; font-size: 14px; font-weight: bold; border-top-left-radius: 5px; border-top-right-radius: 5px; }
            QTabBar::tab:selected { background: #00d084; color: black; border-bottom: 3px solid #00d084; }
            QTabBar::tab:hover { background: #3a3a50; }
        """)
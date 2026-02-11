import json
import os
import shutil
import hashlib
from datetime import datetime
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
                             QPushButton, QFormLayout, QTabWidget, QMessageBox, QFrame, 
                             QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QFileDialog)
from PyQt6.QtCore import Qt
from database.db_manager import DBManager

class SettingsScreen(QWidget):
    CONFIG_FILE = "config.json"

    def __init__(self):
        super().__init__()
        self.db = DBManager()
        self.setup_ui()
        self.load_config()
        self.load_users() # ইউজার লিস্ট লোড হবে

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        # Title
        lbl_title = QLabel("⚙️ Software Settings")
        lbl_title.setStyleSheet("font-size: 24px; font-weight: bold; color: #00d084;")
        layout.addWidget(lbl_title)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #444; background: #2b2b40; }
            QTabBar::tab { background: #3a3a50; color: white; padding: 10px 20px; font-size: 14px; }
            QTabBar::tab:selected { background: #00d084; color: black; font-weight: bold; }
        """)
        
        # 1. Shop Info
        self.tab_general = QWidget()
        self.setup_general_tab()
        self.tabs.addTab(self.tab_general, "🏢 Shop Info")

        # 2. User Management (🔥 নতুন ট্যাব)
        self.tab_users = QWidget()
        self.setup_user_tab()
        self.tabs.addTab(self.tab_users, "👥 User Management")

        # 3. Security
        self.tab_security = QWidget()
        self.setup_security_tab()
        self.tabs.addTab(self.tab_security, "🔐 Security")

        # 4. Backup
        self.tab_backup = QWidget()
        self.setup_backup_tab()
        self.tabs.addTab(self.tab_backup, "💾 Data Backup")

        layout.addWidget(self.tabs)

    # --- TAB 1: General ---
    def setup_general_tab(self):
        layout = QVBoxLayout(self.tab_general)
        form_frame = QFrame()
        form_layout = QFormLayout(form_frame)
        
        style = "padding: 8px; border: 1px solid #555; background: #1e1e2d; color: white; border-radius: 4px;"
        
        self.input_shop_name = QLineEdit()
        self.input_shop_name.setStyleSheet(style)
        self.input_shop_address = QLineEdit()
        self.input_shop_address.setStyleSheet(style)
        self.input_shop_phone = QLineEdit()
        self.input_shop_phone.setStyleSheet(style)

        form_layout.addRow("Shop Name:", self.input_shop_name)
        form_layout.addRow("Address:", self.input_shop_address)
        form_layout.addRow("Phone:", self.input_shop_phone)
        
        layout.addWidget(form_frame)
        
        btn_save = QPushButton("💾 Save Info")
        btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_save.setStyleSheet("background-color: #00d084; color: white; padding: 10px; font-weight: bold;")
        btn_save.clicked.connect(self.save_config)
        layout.addWidget(btn_save)
        layout.addStretch()

    # --- TAB 2: User Management (🔥 নতুন) ---
    def setup_user_tab(self):
        layout = QVBoxLayout(self.tab_users)
        
        # Input Area
        input_layout = QHBoxLayout()
        style = "padding: 8px; border: 1px solid #555; background: #1e1e2d; color: white; border-radius: 4px;"
        
        self.new_user_name = QLineEdit()
        self.new_user_name.setPlaceholderText("Username")
        self.new_user_name.setStyleSheet(style)
        
        self.new_user_pass = QLineEdit()
        self.new_user_pass.setPlaceholderText("Password")
        self.new_user_pass.setStyleSheet(style)
        
        self.new_user_role = QComboBox()
        self.new_user_role.addItems(["staff", "admin"])
        self.new_user_role.setStyleSheet(style)
        
        btn_add = QPushButton("➕ Add User")
        btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_add.setStyleSheet("background-color: #3498db; color: white; padding: 8px 15px; font-weight: bold;")
        btn_add.clicked.connect(self.add_new_user)
        
        input_layout.addWidget(self.new_user_name)
        input_layout.addWidget(self.new_user_pass)
        input_layout.addWidget(self.new_user_role)
        input_layout.addWidget(btn_add)
        
        layout.addLayout(input_layout)
        
        # User List Table
        self.user_table = QTableWidget()
        self.user_table.setColumnCount(3)
        self.user_table.setHorizontalHeaderLabels(["Username", "Role", "Action"])
        self.user_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.user_table.setStyleSheet("background-color: #2b2b40; border: none; gridline-color: #444;")
        layout.addWidget(self.user_table)

    # --- TAB 3: Security ---
    def setup_security_tab(self):
        layout = QVBoxLayout(self.tab_security)
        
        lbl = QLabel("Change Admin Password")
        lbl.setStyleSheet("font-size: 16px; margin-bottom: 10px; color: white;")
        layout.addWidget(lbl)
        
        style = "padding: 8px; border: 1px solid #555; background: #1e1e2d; color: white; border-radius: 4px;"
        self.curr_pass = QLineEdit()
        self.curr_pass.setPlaceholderText("Current Password")
        self.curr_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.curr_pass.setStyleSheet(style)
        
        self.new_pass = QLineEdit()
        self.new_pass.setPlaceholderText("New Password")
        self.new_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_pass.setStyleSheet(style)
        
        layout.addWidget(self.curr_pass)
        layout.addWidget(self.new_pass)
        
        btn_update = QPushButton("🔐 Update Password")
        btn_update.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_update.setStyleSheet("background-color: #e74c3c; color: white; padding: 10px; font-weight: bold; margin-top: 10px;")
        btn_update.clicked.connect(self.update_password)
        layout.addWidget(btn_update)
        layout.addStretch()

    # --- TAB 4: Backup ---
    def setup_backup_tab(self):
        layout = QVBoxLayout(self.tab_backup)
        
        lbl = QLabel("Create a backup of your database to prevent data loss.")
        lbl.setStyleSheet("font-size: 14px; margin-bottom: 20px; color: #ccc;")
        layout.addWidget(lbl)
        
        btn_backup = QPushButton("☁️ Create Backup")
        btn_backup.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_backup.setStyleSheet("background-color: #8e44ad; color: white; padding: 15px; font-size: 16px; font-weight: bold;")
        btn_backup.clicked.connect(self.create_backup)
        layout.addWidget(btn_backup)
        layout.addStretch()

    # --- FUNCTIONS ---
    
    def add_new_user(self):
        user = self.new_user_name.text().strip()
        pwd = self.new_user_pass.text().strip()
        role = self.new_user_role.currentText()
        
        if not user or not pwd:
            QMessageBox.warning(self, "Error", "Username and Password required!")
            return
            
        success, msg = self.db.add_user(user, pwd, role)
        if success:
            QMessageBox.information(self, "Success", msg)
            self.new_user_name.clear()
            self.new_user_pass.clear()
            self.load_users()
        else:
            QMessageBox.critical(self, "Error", msg)

    def load_users(self):
        self.user_table.setRowCount(0)
        users = self.db.fetch_data("SELECT username, role FROM users")
        for row, (user, role) in enumerate(users):
            self.user_table.insertRow(row)
            self.user_table.setItem(row, 0, QTableWidgetItem(user))
            self.user_table.setItem(row, 1, QTableWidgetItem(role))
            
            if user != 'admin':
                btn_del = QPushButton("❌ Delete")
                btn_del.setCursor(Qt.CursorShape.PointingHandCursor)
                btn_del.setStyleSheet("background-color: #c0392b; color: white; font-weight: bold;")
                btn_del.clicked.connect(lambda _, u=user: self.delete_user(u))
                self.user_table.setCellWidget(row, 2, btn_del)
            else:
                item = QTableWidgetItem("Main Admin")
                item.setForeground(Qt.GlobalColor.green)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.user_table.setItem(row, 2, item)

    def delete_user(self, username):
        if QMessageBox.question(self, "Confirm", f"Delete user '{username}'?") == QMessageBox.StandardButton.Yes:
            success, msg = self.db.delete_user(username)
            if success:
                self.load_users()
            else:
                QMessageBox.warning(self, "Error", msg)

    def load_config(self):
        if os.path.exists(self.CONFIG_FILE):
            try:
                with open(self.CONFIG_FILE, "r") as f:
                    data = json.load(f)
                    self.input_shop_name.setText(data.get("name", ""))
                    self.input_shop_address.setText(data.get("address", ""))
                    self.input_shop_phone.setText(data.get("phone", ""))
            except: pass

    def save_config(self):
        data = {
            "name": self.input_shop_name.text(),
            "address": self.input_shop_address.text(),
            "phone": self.input_shop_phone.text()
        }
        with open(self.CONFIG_FILE, "w") as f:
            json.dump(data, f)
        QMessageBox.information(self, "Success", "Shop Info Saved!")

    def update_password(self):
        curr = self.curr_pass.text()
        new = self.new_pass.text()
        
        if not curr or not new:
             QMessageBox.warning(self, "Error", "Fields cannot be empty!")
             return

        hashed = hashlib.sha256(curr.encode()).hexdigest()
        
        conn = self.db.get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username='admin' AND password=?", (hashed,))
        if c.fetchone():
            new_hash = hashlib.sha256(new.encode()).hexdigest()
            c.execute("UPDATE users SET password=? WHERE username='admin'", (new_hash,))
            conn.commit()
            QMessageBox.information(self, "Success", "Password Updated!")
            self.curr_pass.clear()
            self.new_pass.clear()
        else:
            QMessageBox.warning(self, "Error", "Wrong Current Password!")
        conn.close()

    def create_backup(self):
        # ব্যাকআপ ফোল্ডার চেক করা
        if not os.path.exists("backups"): os.makedirs("backups")
        
        ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        backup_path = f"backups/backup_{ts}.db"
        
        try:
            shutil.copy2("shop.db", backup_path)
            QMessageBox.information(self, "Success", f"Backup Created Successfully!\nLocation: {backup_path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Backup Failed: {e}")
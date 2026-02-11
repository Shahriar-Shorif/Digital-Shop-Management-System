# ui/login_screen.py
import hashlib
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QLineEdit, 
                             QPushButton, QFrame, QMessageBox)
from PyQt6.QtCore import Qt, pyqtSignal # 🔥 pyqtSignal অ্যাড করা হয়েছে
from database.db_manager import DBManager

class LoginScreen(QWidget):
    # সফল লগিন হলে এই সিগন্যাল মেইন ফাইলকে জানাবে
    login_successful = pyqtSignal(str) 

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Secure Login - Digital Shop")
        self.setGeometry(450, 200, 400, 500)
        self.setStyleSheet("background-color: #2b2b40;")
        self.db = DBManager()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setFixedSize(320, 380)
        card.setStyleSheet("""
            QFrame { background-color: #3a3a50; border-radius: 15px; border: 1px solid #444; }
        """)
        
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(20)
        card_layout.setContentsMargins(30, 30, 30, 30)

        lbl_title = QLabel("🔐 ADMIN LOGIN")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_title.setStyleSheet("font-size: 22px; font-weight: bold; color: #00d084; margin-bottom: 10px;")
        card_layout.addWidget(lbl_title)

        self.input_user = QLineEdit()
        self.input_user.setPlaceholderText("Username")
        self.input_user.setFixedHeight(45)
        self.input_user.setStyleSheet("""
            QLineEdit { background-color: #2b2b40; color: white; padding: 10px; border: 1px solid #555; border-radius: 8px; }
            QLineEdit:focus { border: 1px solid #00d084; }
        """)
        card_layout.addWidget(self.input_user)

        self.input_pass = QLineEdit()
        self.input_pass.setPlaceholderText("Password")
        self.input_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_pass.setFixedHeight(45)
        self.input_pass.setStyleSheet(self.input_user.styleSheet())
        self.input_pass.returnPressed.connect(self.handle_login)
        card_layout.addWidget(self.input_pass)

        btn_login = QPushButton("🚀 LOGIN")
        btn_login.setFixedHeight(50)
        btn_login.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_login.setStyleSheet("""
            QPushButton { background-color: #00d084; color: white; font-weight: bold; font-size: 16px; border-radius: 8px; }
            QPushButton:hover { background-color: #27ae60; }
        """)
        btn_login.clicked.connect(self.handle_login)
        card_layout.addWidget(btn_login)

        layout.addWidget(card)

    def handle_login(self):
        username = self.input_user.text().strip()
        password = self.input_pass.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Error", "Enter username & password!")
            return

        hashed_pass = hashlib.sha256(password.encode()).hexdigest()
        
        conn = self.db.get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT username, role FROM users WHERE username=? AND password=?", (username, hashed_pass))
        user = cursor.fetchone()
        conn.close()

        if user:
            # 🔥 আমরা সরাসরি উইন্ডো ওপেন করব না, সিগন্যাল পাঠাবো
            user_role = user[1]
            self.login_successful.emit(user_role)
        else:
            QMessageBox.critical(self, "Failed", "Invalid Username or Password!")
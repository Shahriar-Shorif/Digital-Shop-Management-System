# main.py
import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPalette, QColor
from PyQt6.QtCore import Qt
from ui.login_screen import LoginScreen
from ui.main_window import MainWindow

class AppController:
    def __init__(self):
        self.login_window = None
        self.main_window = None

    def show_login(self):
        self.login_window = LoginScreen()
        # লগিন সফল হলে show_main কল হবে
        self.login_window.login_successful.connect(self.show_main)
        self.login_window.show()

    def show_main(self, user_role):
        # লগিন উইন্ডো বন্ধ করা
        if self.login_window:
            self.login_window.close()
        
        # মেইন উইন্ডো ওপেন করা
        self.main_window = MainWindow(user_role)
        # লগআউট করলে আবার show_login কল হবে
        self.main_window.logout_signal.connect(self.show_login)
        self.main_window.show()

def apply_dark_theme(app):
    app.setStyle("Fusion")
    palette = QPalette()
    dark_gray = QColor(45, 45, 45)
    gray = QColor(53, 53, 53)
    black = QColor(25, 25, 25)
    
    palette.setColor(QPalette.ColorRole.Window, dark_gray)
    palette.setColor(QPalette.ColorRole.WindowText, Qt.GlobalColor.white)
    palette.setColor(QPalette.ColorRole.Base, black)
    palette.setColor(QPalette.ColorRole.AlternateBase, dark_gray)
    palette.setColor(QPalette.ColorRole.ToolTipBase, Qt.GlobalColor.white)
    palette.setColor(QPalette.ColorRole.ToolTipText, Qt.GlobalColor.white)
    palette.setColor(QPalette.ColorRole.Text, Qt.GlobalColor.white)
    palette.setColor(QPalette.ColorRole.Button, dark_gray)
    palette.setColor(QPalette.ColorRole.ButtonText, Qt.GlobalColor.white)
    palette.setColor(QPalette.ColorRole.BrightText, Qt.GlobalColor.red)
    palette.setColor(QPalette.ColorRole.Link, QColor(42, 130, 218))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(42, 130, 218))
    palette.setColor(QPalette.ColorRole.HighlightedText, Qt.GlobalColor.black)
    app.setPalette(palette)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    apply_dark_theme(app)
    
    controller = AppController()
    controller.show_login() # শুরু
    
    sys.exit(app.exec())
import sys
from PyQt5.QtWidgets import QApplication
from window_auth import AuthWindow

class CryptoApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.current_user = None
        
    def run(self):
        auth_window = AuthWindow(self)
        auth_window.show()
        sys.exit(self.app.exec_())

if __name__ == "__main__":
    app = CryptoApp()
    app.run()
from PyQt5.QtWidgets import (QMainWindow, QStackedWidget)
from PyQt5.QtCore import Qt
from window_profile import ProfilePage
from window_encryption import EncryptionPage
from window_userpanel import UserPanel

class MainWindow(QMainWindow):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.setWindowTitle("CryptoApp")
        self.setMinimumSize(800, 600)
        self.setup_ui()
        
    def setup_ui(self):
        # Устанавливаем стиль для главного окна
        self.setStyleSheet("QMainWindow { background-color: #1a1a1a; }")
        
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)
        
        # Создаем страницы
        self.encryption_page = EncryptionPage(self)
        self.profile_page = ProfilePage(self)
        
        # Добавляем страницы
        self.stacked_widget.addWidget(self.encryption_page)
        self.stacked_widget.addWidget(self.profile_page)
        
        self.show_encryption_page()
        self.setup_user_panel()
        
    def setup_user_panel(self):
        """Создает панель пользователя в правом нижнем углу"""
        self.user_panel = UserPanel(self)
        self.update_user_panel_position()
        
    def resizeEvent(self, event):
        """Обновляет позицию панели при изменении размера окна"""
        self.update_user_panel_position()
        super().resizeEvent(event)
        
    def update_user_panel_position(self):
        """Обновляет позицию панели пользователя"""
        if hasattr(self, 'user_panel'):
            self.user_panel.move(self.width() - 190, self.height() - 60)
        
    def show_encryption_page(self):
        """Показывает страницу шифрования"""
        self.stacked_widget.setCurrentWidget(self.encryption_page)
        
    def show_profile_page(self):
        """Показывает страницу профиля"""
        self.profile_page.update_user_info()
        self.stacked_widget.setCurrentWidget(self.profile_page)
        
    def logout(self):
        """Выход из системы"""
        from window_auth import AuthWindow
        self.auth_window = AuthWindow(self.app)
        self.auth_window.show()
        self.close()
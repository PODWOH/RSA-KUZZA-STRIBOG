from PyQt5.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QMenu
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QPixmap, QPainter
import os

class UserPanel(QFrame):
    def __init__(self, main_window):
        super().__init__(main_window)
        self.main_window = main_window
        self.setup_ui()
        
    def setup_ui(self):
        self.setStyleSheet("""
            QFrame {
                background-color: #2a2a2a;
                border: 2px solid #ffffff;
                border-radius: 25px;
            }
        """)
        self.setFixedSize(180, 50)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 10, 5)
        
        # Круглая иконка для лого
        self.icon_label = QLabel()
        self.icon_label.setFixedSize(40, 40)
        self.icon_label.setStyleSheet("""
            QLabel {
                background-color: #ffffff;
                border-radius: 20px;
                border: 2px solid #000000;
            }
        """)
        
        # Загружаем лого
        self.load_logo()
        
        # Имя пользователя
        self.user_label = QLabel(self.main_window.app.current_user["username"])
        self.user_label.setStyleSheet("color: #ffffff; font-family: Arial; font-size: 10px; font-weight: bold;")
        
        # Кнопка меню
        self.menu_btn = QPushButton("⋮")
        self.menu_btn.setFixedSize(30, 30)
        self.menu_btn.setStyleSheet("""
            QPushButton {
                background-color: #000000;
                color: #ffffff;
                border: 1px solid #ffffff;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #333333;
            }
        """)
        
        layout.addWidget(self.icon_label)
        layout.addWidget(self.user_label)
        layout.addStretch()
        layout.addWidget(self.menu_btn)
        
        # Настраиваем меню
        self.setup_menu()
        
    def load_logo(self):
        """Загружает логотип logo.png"""
        try:
            # Ищем файл logo.png в разных местах
            logo_paths = [
                "image1.png"
            ]
            
            pixmap = None
            for path in logo_paths:
                if os.path.exists(path):
                    pixmap = QPixmap(path)
                    break
            
            if pixmap and not pixmap.isNull():
                # Масштабируем и обрезаем до круга
                pixmap = pixmap.scaled(36, 36, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
                
                # Круглая обрезка
                result_pixmap = QPixmap(36, 36)
                result_pixmap.fill(Qt.transparent)
                
                painter = QPainter(result_pixmap)
                painter.setRenderHint(QPainter.Antialiasing)
                painter.setBrush(Qt.white)
                painter.drawEllipse(0, 0, 36, 36)
                painter.setCompositionMode(QPainter.CompositionMode_SourceIn)
                painter.drawPixmap(0, 0, pixmap)
                painter.end()
                
                self.icon_label.setPixmap(result_pixmap)
            else:
                # Заглушка если лого не найдено
                print(f"Error loading logo: {e}")
                
        except Exception as e:
            print(f"Error loading logo: {e}")


        
    def setup_menu(self):
        """Настраивает выпадающее меню"""
        self.user_menu = QMenu(self.main_window)
        self.user_menu.setStyleSheet("""
            QMenu {
                background-color: #2a2a2a;
                color: #ffffff;
                border: 2px solid #ffffff;
                border-radius: 5px;
            }
            QMenu::item {
                padding: 8px 20px;
                font-family: Arial;
            }
            QMenu::item:selected {
                background-color: #444444;
            }
        """)

        user = self.main_window.app.current_user
        if user['role'] != 'guest':
            profile_action = self.user_menu.addAction(" Личный кабинет")
            profile_action.triggered.connect(self.main_window.show_profile_page)

        logout_action = self.user_menu.addAction(" Выйти")
        logout_action.triggered.connect(self.main_window.logout)

        self.menu_btn.setMenu(self.user_menu)

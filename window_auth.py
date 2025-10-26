# window_auth.py
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLineEdit, QPushButton, QLabel, QMessageBox,
                             QFrame, QStackedWidget)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPixmap, QPainter
import os
from bd_operate import db
from dopauth import confirm_with_qr_code, confirm_with_email

class AuthWindow(QMainWindow):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.setWindowTitle("CryptoApp")
        self.setFixedSize(450, 500)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #000000;
                color: #ffffff;
            }
            QWidget {
                background-color: #000000;
                color: #ffffff;
            }
        """)

        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        self.stacked_widget = QStackedWidget()
        layout = QVBoxLayout(central_widget)
        layout.addWidget(self.stacked_widget)

        self.login_page = self.create_login_page()
        self.register_page = self.create_register_page()

        self.stacked_widget.addWidget(self.login_page)
        self.stacked_widget.addWidget(self.register_page)

        self.show_login_page()

    def create_login_page(self):
        """Создает страницу входа"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(20)

        self.image_label = QLabel()
        self.image_label.setFixedSize(100, 100)
        self.image_label.setAlignment(Qt.AlignCenter)
        self.load_auth_image()
        layout.addWidget(self.image_label, alignment=Qt.AlignCenter)

        title = QLabel("CryptoApp")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        subtitle = QLabel("Вход в систему")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setFont(QFont("Arial", 10))
        subtitle.setStyleSheet("color: #ffffff;")
        layout.addWidget(subtitle)

        input_frame = QFrame()
        input_layout = QVBoxLayout(input_frame)
        input_layout.setSpacing(15)

        login_label = QLabel("Логин:")
        login_label.setFont(QFont("Arial", 10, QFont.Bold))
        login_label.setStyleSheet("color: #ffffff;")
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Введите ваш логин")

        password_label = QLabel("Пароль:")
        password_label.setFont(QFont("Arial", 10, QFont.Bold))
        password_label.setStyleSheet("color: #ffffff;")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Введите ваш пароль")
        self.password_input.setEchoMode(QLineEdit.Password)

        input_layout.addWidget(login_label)
        input_layout.addWidget(self.login_input)
        input_layout.addWidget(password_label)
        input_layout.addWidget(self.password_input)
        layout.addWidget(input_frame)

        self.login_btn = QPushButton("Войти")
        self.login_btn.clicked.connect(self.login)
        layout.addWidget(self.login_btn)

        buttons_layout = QHBoxLayout()

        self.guest_btn = QPushButton("Войти как гость")
        self.guest_btn.clicked.connect(self.login_as_guest)

        self.to_register_btn = QPushButton("Зарегистрироваться")
        self.to_register_btn.clicked.connect(self.show_register_page)

        buttons_layout.addWidget(self.guest_btn)
        buttons_layout.addWidget(self.to_register_btn)
        layout.addLayout(buttons_layout)

        return page

    def login(self):
        """Обработка входа пользователя"""
        login = self.login_input.text().strip()
        password = self.password_input.text()

        if not login or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return

        if db.verify_password(login, password):
            user_data = db.get_user(login)
            if user_data:


               
                if not confirm_with_email("pud.dingo_895@mail.ru"):
                    return
 
 
                if not confirm_with_qr_code():
                    return
                
 

                self.app.current_user = {
                    "username": login,
                    "is_guest": False,
                    "user_id": user_data['id'],
                    "role": user_data['role']
                }
                QMessageBox.information(self, "Успех", f"Добро пожаловать, {login}!")
                self.open_main_window()
            else:
                QMessageBox.warning(self, "Ошибка", "Пользователь не найден")
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")

    def create_register_page(self):
        """Создает страницу регистрации"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(20)

        register_image_label = QLabel()
        register_image_label.setFixedSize(100, 100)
        register_image_label.setAlignment(Qt.AlignCenter)
        self.load_auth_image_for_widget(register_image_label)
        layout.addWidget(register_image_label, alignment=Qt.AlignCenter)

        title = QLabel("CryptoApp")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        subtitle = QLabel("Регистрация")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setFont(QFont("Arial", 10))
        subtitle.setStyleSheet("color: #ffffff;")
        layout.addWidget(subtitle)

        input_frame = QFrame()
        input_layout = QVBoxLayout(input_frame)
        input_layout.setSpacing(15)

        reg_login_label = QLabel("Логин:")
        reg_login_label.setFont(QFont("Arial", 10, QFont.Bold))
        reg_login_label.setStyleSheet("color: #ffffff;")
        self.reg_login_input = QLineEdit()
        self.reg_login_input.setPlaceholderText("Придумайте логин")

        reg_password_label = QLabel("Пароль:")
        reg_password_label.setFont(QFont("Arial", 10, QFont.Bold))
        reg_password_label.setStyleSheet("color: #ffffff;")
        self.reg_password_input = QLineEdit()
        self.reg_password_input.setPlaceholderText("Придумайте пароль")
        self.reg_password_input.setEchoMode(QLineEdit.Password)

        confirm_password_label = QLabel("Подтвердите пароль:")
        confirm_password_label.setFont(QFont("Arial", 10, QFont.Bold))
        confirm_password_label.setStyleSheet("color: #ffffff;")
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("Повторите пароль")
        self.confirm_password_input.setEchoMode(QLineEdit.Password)

        input_layout.addWidget(reg_login_label)
        input_layout.addWidget(self.reg_login_input)
        input_layout.addWidget(reg_password_label)
        input_layout.addWidget(self.reg_password_input)
        input_layout.addWidget(confirm_password_label)
        input_layout.addWidget(self.confirm_password_input)
        layout.addWidget(input_frame)

        self.register_btn = QPushButton("Зарегистрироваться")
        self.register_btn.clicked.connect(self.register)
        layout.addWidget(self.register_btn)

        back_btn = QPushButton("← Назад к входу")
        back_btn.clicked.connect(self.show_login_page)
        layout.addWidget(back_btn)

        return page

    def load_auth_image(self):
        """Загружает картинку для основного image_label"""
        self.load_auth_image_for_widget(self.image_label)

    def load_auth_image_for_widget(self, widget):
        """Загружает картинку для указанного виджета"""
        try:
            image_paths = ["logo.png"]

            pixmap = None
            for path in image_paths:
                if os.path.exists(path):
                    pixmap = QPixmap(path)
                    break

            if pixmap and not pixmap.isNull():
                result_pixmap = QPixmap(100, 100)
                result_pixmap.fill(Qt.transparent)

                painter = QPainter(result_pixmap)
                painter.setRenderHint(QPainter.Antialiasing)
                painter.setBrush(Qt.white)
                painter.setPen(Qt.NoPen)
                painter.drawEllipse(0, 0, 100, 100)
                painter.setCompositionMode(QPainter.CompositionMode_SourceOver)

                scaled_pixmap = pixmap.scaled(100, 100, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
                x = (100 - scaled_pixmap.width()) // 2
                y = (100 - scaled_pixmap.height()) // 2

                painter.drawPixmap(x, y, scaled_pixmap)
                painter.end()

                widget.setPixmap(result_pixmap)
            else:
                print("Картинка logo.png не найдена")

        except Exception as e:
            print(f"Error loading auth image: {e}")

    def show_login_page(self):
        """Показывает страницу входа"""
        self.stacked_widget.setCurrentWidget(self.login_page)
        self.login_input.clear()
        self.password_input.clear()
        self.setWindowTitle("CryptoApp")

    def show_register_page(self):
        """Показывает страницу регистрации"""
        self.stacked_widget.setCurrentWidget(self.register_page)
        self.reg_login_input.clear()
        self.reg_password_input.clear()
        self.confirm_password_input.clear()
        self.setWindowTitle("CryptoApp")

    def login_as_guest(self):
        """Вход как гость"""
        if db.verify_password("guest", "guest"):
            user_data = db.get_user("guest")
            if user_data:
                self.app.current_user = {
                    "username": "guest",
                    "is_guest": True,
                    "user_id": user_data['id'],
                    "role": user_data['role']
                }
                QMessageBox.information(self, "Гостевой режим", "Вы вошли как гость")
                self.open_main_window()
            else:
                QMessageBox.warning(self, "Ошибка", "Гостевой аккаунт не настроен")
        else:
            QMessageBox.warning(self, "Ошибка", "Гостевой аккаунт не доступен")

    def register(self):
        """Обработка регистрации пользователя"""
        login = self.reg_login_input.text().strip()
        password = self.reg_password_input.text()
        confirm_password = self.confirm_password_input.text()

        if not login or not password or not confirm_password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return

        if len(password) < 4:
            QMessageBox.warning(self, "Ошибка", "Пароль должен содержать минимум 4 символа")
            return

        if password != confirm_password:
            QMessageBox.warning(self, "Ошибка", "Пароли не совпадают")
            return

        success = db.create_user(login, password, "user")
        if success:
            QMessageBox.information(self, "Успех", "Пользователь успешно зарегистрирован!")

            user_data = db.get_user(login)
            if user_data:
                self.app.current_user = {
                    "username": login,
                    "is_guest": False,
                    "user_id": user_data['id'],
                    "role": user_data['role']
                }
                self.open_main_window()
        else:
            QMessageBox.warning(self, "Ошибка", "Не удалось создать пользователя. Возможно, логин уже занят.")

    def open_main_window(self):
        """Открывает главное окно приложения"""
        from window_main import MainWindow
        self.main_window = MainWindow(self.app)
        self.main_window.show()
        self.close()

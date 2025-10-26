# doauth.py
from PyQt5.QtWidgets import (QMessageBox, QDialog, QVBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QHBoxLayout, QTextEdit)
from PyQt5.QtGui import QPixmap, QFont
from PyQt5.QtCore import Qt, QTimer, QObject, pyqtSignal
import qrcode
import io
import secrets
import string
import requests
import json
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtWebChannel import QWebChannel
from email_auth import email_auth  


class EmailCodeDialog(QDialog):
    def __init__(self, parent=None, email=""):
        super().__init__(parent)
        self.setWindowTitle("Подтверждение по email")
        self.setFixedSize(350, 250)
        self.email = email
        
        layout = QVBoxLayout(self)
        
        self.label = QLabel(f"Код подтверждения отправлен на:\n{email}")
        self.label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.label)
        
        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("Введите 6-значный код")
        self.code_input.setMaxLength(6)
        self.code_input.textChanged.connect(self.on_code_changed)
        layout.addWidget(self.code_input)
        
        self.timer_label = QLabel("Код действителен: 10:00")
        self.timer_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.timer_label)
        
        buttons_layout = QHBoxLayout()
        
        self.confirm_btn = QPushButton("Подтвердить")
        self.confirm_btn.clicked.connect(self.verify_code)
        self.confirm_btn.setEnabled(False)
        
        self.resend_btn = QPushButton("Отправить код повторно")
        self.resend_btn.clicked.connect(self.resend_code)
        
        buttons_layout.addWidget(self.confirm_btn)
        buttons_layout.addWidget(self.resend_btn)
        layout.addLayout(buttons_layout)
        
        # Таймер обратного отсчета
        self.time_left = 600  # 10 минут в секундах
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_timer)
        self.timer.start(1000)
        
    def on_code_changed(self, text):
        """Активация кнопки подтверждения при вводе 6 цифр"""
        self.confirm_btn.setEnabled(len(text) == 6 and text.isdigit())
        
    def update_timer(self):
        """Обновление таймера обратного отсчета"""
        self.time_left -= 1
        if self.time_left <= 0:
            self.timer.stop()
            self.timer_label.setText("Время истекло!")
            self.confirm_btn.setEnabled(False)
            return
            
        minutes = self.time_left // 60
        seconds = self.time_left % 60
        self.timer_label.setText(f"Код действителен: {minutes:02d}:{seconds:02d}")
        
    def verify_code(self):
        code = self.code_input.text()
        if email_auth.verify_code(self.email, code):
            self.accept()
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный код подтверждения")
            
    def resend_code(self):
        if email_auth.send_verification_code(self.email):
            self.time_left = 600
            self.code_input.clear()
            QMessageBox.information(self, "Успех", "Код отправлен повторно!")
        else:
            QMessageBox.warning(self, "Ошибка", "Не удалось отправить код")


class QRCodeDialog(QDialog):
    def __init__(self, parent=None, code=None):
        super().__init__(parent)
        self.setWindowTitle("QR-код для подтверждения")
        self.setFixedSize(300, 400)

        layout = QVBoxLayout(self)

        self.label = QLabel("Отсканируйте QR-код:")
        layout.addWidget(self.label)

        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(f"AUTH_CODE:{code}")
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='PNG')
        img_byte_arr = img_byte_arr.getvalue()

        pixmap = QPixmap()
        pixmap.loadFromData(img_byte_arr)
        self.qr_label = QLabel()
        self.qr_label.setPixmap(pixmap)
        self.qr_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.qr_label)


        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("Введите код из QR")
        layout.addWidget(self.code_input)

        self.confirm_btn = QPushButton("Подтвердить")
        self.confirm_btn.clicked.connect(self.confirm_code)
        layout.addWidget(self.confirm_btn)

        self.generated_code = code

    def confirm_code(self):
        """Проверка введенного кода"""
        if self.code_input.text() == self.generated_code:
            self.accept()
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный код")


def confirm_with_qr_code():
    """Подтверждение через QR-код"""
    code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))
    dialog = QRCodeDialog(code=code)
    if dialog.exec_() == QDialog.Accepted:
        return True
    return False


def confirm_with_email(email):
    """Подтверждение через email"""
    # Сначала отправляем код
    if not email_auth.send_verification_code(email):
        QMessageBox.warning(None, "Ошибка", "Не удалось отправить код подтверждения")
        return False
    
    # Показываем диалог ввода кода
    dialog = EmailCodeDialog(email=email)
    return dialog.exec_() == QDialog.Accepted
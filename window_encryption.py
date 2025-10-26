from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QTextEdit, 
                             QFileDialog, QMessageBox, QGridLayout)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import os
from datetime import datetime
import shutil

from file_worker import file_worker

class EncryptionPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Заголовок
        title = QLabel("Шифрование данных")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #ffffff; font-family: Arial; font-size: 16px; font-weight: bold;")
        layout.addWidget(title)
        
        # Поле ввода
        input_layout = QHBoxLayout()
        self.text_input = QTextEdit()
        self.text_input.setStyleSheet("""
            QTextEdit {
                background-color: #2a2a2a;
                color: #ffffff;
                border: 2px solid #ffffff;
                border-radius: 5px;
                font-family: Arial;
                font-size: 12px;
                padding: 15px;
            }
        """)
        self.text_input.setPlaceholderText("Введите текст для шифрования или выберите файл...")
        self.text_input.setMinimumHeight(200)
        input_layout.addWidget(self.text_input)
        
        # Кнопки справа от поля ввода
        buttons_layout = QVBoxLayout()
        buttons_layout.setSpacing(10)
        
        # Кнопка общего шифрования
        self.encrypt_btn = QPushButton(" Общее\nшифрование")
        self.encrypt_btn.clicked.connect(self.encrypt_combined)
        self.encrypt_btn.setToolTip("Шифрование обоими алгоритмами (RSA + Кузнечик)")
        buttons_layout.addWidget(self.encrypt_btn)
        
        # Кнопка шифрования RSA
        self.encrypt_rsa_btn = QPushButton(" RSA\nшифрование")
        self.encrypt_rsa_btn.clicked.connect(self.encrypt_rsa_only)
        self.encrypt_rsa_btn.setToolTip("Шифрование только алгоритмом RSA")
        buttons_layout.addWidget(self.encrypt_rsa_btn)
        
        # Кнопка шифрования Кузнечиком
        self.encrypt_kuznechik_btn = QPushButton(" Кузнечик\nшифрование")

        self.encrypt_kuznechik_btn.clicked.connect(self.encrypt_kuznechik_only)
        self.encrypt_kuznechik_btn.setToolTip("Шифрование только алгоритмом Кузнечик")
        buttons_layout.addWidget(self.encrypt_kuznechik_btn)
        
        # Кнопка выбора файла
        self.file_btn = QPushButton(" Выбрать файл")
        
        self.file_btn.clicked.connect(self.select_file)
        buttons_layout.addWidget(self.file_btn)
        
        input_layout.addLayout(buttons_layout)
        layout.addLayout(input_layout)
        
        # Панель информации о шифровании
        info_layout = QHBoxLayout()
        
        self.info_label = QLabel("Выберите метод шифрования")

        self.info_label.setAlignment(Qt.AlignCenter)
        info_layout.addWidget(self.info_label)
        
        layout.addLayout(info_layout)
        
        # Кнопка скачивания отчета
        self.download_btn = QPushButton(" Скачать отчет (PDF)")
        
        self.download_btn.clicked.connect(self.download_report)
        self.download_btn.setVisible(False)
        self.download_btn.setEnabled(False)
        layout.addWidget(self.download_btn)
        
        # Переменные для хранения результатов
        self.last_pdf_path = None
        self.last_encryption_type = None
        
    def encrypt_combined(self):
        """Общее шифрование обоими алгоритмами"""
        text = self.text_input.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "Ошибка", "Введите текст для шифрования")
            return
            
        self.show_encryption_in_progress("Общее шифрование (RSA + Кузнечик)...")
        
        try:
            user = self.main_window.app.current_user
            result = file_worker.encrypt_combined(
                user["username"],
                user["user_id"], 
                text
            )
            
            if result:
                self.last_pdf_path = result['pdf_path']
                self.last_encryption_type = "combined"
                self.show_encryption_success("Текст успешно зашифрован обоими алгоритмами!")
                self.enable_download_button()
            else:
                self.show_encryption_error("Ошибка при комбинированном шифровании")
                
        except Exception as e:
            self.show_encryption_error(f"Ошибка при шифровании: {str(e)}")
    
    def encrypt_rsa_only(self):
        """Шифрование только алгоритмом RSA"""
        text = self.text_input.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "Ошибка", "Введите текст для шифрования")
            return
            
        self.show_encryption_in_progress("Шифрование RSA...")
        
        try:
            user = self.main_window.app.current_user
            rsa_encrypted = file_worker.encrypt_rsa_python(user["user_id"], text)
            
            if rsa_encrypted:
                # Создаем PDF отчет только с RSA шифрованием
                pdf_path = file_worker.create_single_algorithm_pdf(
                    user["username"], 
                    user["user_id"],
                    text,
                    rsa_encrypted,
                    None,
                    "RSA"
                )
                
                if pdf_path:
                    self.last_pdf_path = pdf_path
                    self.last_encryption_type = "rsa"
                    self.show_encryption_success("Текст успешно зашифрован алгоритмом RSA!")
                    self.enable_download_button()
                else:
                    self.show_encryption_error("Ошибка при создании PDF отчета")
            else:
                self.show_encryption_error("Ошибка при RSA шифровании")
                
        except Exception as e:
            self.show_encryption_error(f"Ошибка при RSA шифровании: {str(e)}")
    
    def encrypt_kuznechik_only(self):
        """Шифрование только алгоритмом Кузнечик"""
        text = self.text_input.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "Ошибка", "Введите текст для шифрования")
            return
            
        self.show_encryption_in_progress("Шифрование Кузнечик...")
        
        try:
            user = self.main_window.app.current_user
            kuznechik_encrypted = file_worker.encrypt_kuznechik_rust(user["user_id"], text)
            
            if kuznechik_encrypted:
                # Создаем PDF отчет только с Кузнечик шифрованием
                pdf_path = file_worker.create_single_algorithm_pdf(
                    user["username"], 
                    user["user_id"],
                    text,
                    None,
                    kuznechik_encrypted,
                    "KUZAZZ"
                )
                
                if pdf_path:
                    self.last_pdf_path = pdf_path
                    self.last_encryption_type = "kuznechik"
                    self.show_encryption_success("Текст успешно зашифрован алгоритмом Кузнечик!")
                    self.enable_download_button()
                else:
                    self.show_encryption_error("Ошибка при создании PDF отчета")
            else:
                self.show_encryption_error("Ошибка при шифровании Кузнечиком")
                
        except Exception as e:
            self.show_encryption_error(f"Ошибка при шифровании Кузнечиком: {str(e)}")
    
   
    
    def wrap_text(self, text, max_length):
        """Разбивает текст на строки заданной максимальной длины"""
        lines = []
        while text:
            if len(text) <= max_length:
                lines.append(text)
                break
            else:
                space_index = text.rfind(' ', 0, max_length)
                if space_index == -1:
                    space_index = max_length
                lines.append(text[:space_index])
                text = text[space_index:].strip()
        return lines
    
    def show_encryption_in_progress(self, message):
        """Показывает сообщение о процессе шифрования"""
        self.info_label.setText(f"⏳ {message}")

        self.set_buttons_enabled(False)
    
    def show_encryption_success(self, message):
        """Показывает сообщение об успешном шифровании"""
        self.info_label.setText(f" {message}")

        self.set_buttons_enabled(True)
    
    def show_encryption_error(self, message):
        """Показывает сообщение об ошибке шифрования"""
        self.info_label.setText(f" {message}")

        self.set_buttons_enabled(True)
        QMessageBox.critical(self, "Ошибка", message)
    
    def set_buttons_enabled(self, enabled):
        """Включает/выключает кнопки шифрования"""
        self.encrypt_btn.setEnabled(enabled)
        self.encrypt_rsa_btn.setEnabled(enabled)
        self.encrypt_kuznechik_btn.setEnabled(enabled)
        self.file_btn.setEnabled(enabled)
    
    def enable_download_button(self):
        """Активирует кнопку скачивания отчета"""
        self.download_btn.setVisible(True)
        self.download_btn.setEnabled(True)
    
    def select_file(self):
        """Выбор файла для шифрования"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Выберите файл", 
            "", 
            "Текстовые файлы (*.txt);;Все файлы (*)"
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
                    self.text_input.setPlainText(content)
                    self.info_label.setText(f"📁 Загружен файл: {file_path.split('/')[-1]}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось прочитать файл: {str(e)}")
    
    def download_report(self):
        """Скачивание PDF отчета (улучшенная версия)"""
        if not self.last_pdf_path or not os.path.exists(self.last_pdf_path):
            QMessageBox.warning(self, "Ошибка", "PDF отчет не найден или не был сгенерирован.")
            return

        try:
            save_path, _ = QFileDialog.getSaveFileName(
                self,
                "Сохранить отчет PDF",
                f"crypto_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                "PDF files (*.pdf)"
            )

            if save_path:
                shutil.copy2(self.last_pdf_path, save_path)
                QMessageBox.information(self, "Успех", f"Отчет успешно сохранен:\n{save_path}")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить отчет: {str(e)}")

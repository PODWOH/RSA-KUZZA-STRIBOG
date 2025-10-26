from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QTableWidget, QTableWidgetItem, QComboBox, QHeaderView, QFileDialog,
    QMessageBox, QDialog, QLineEdit, QScrollArea, QSizePolicy, QTextEdit
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QPixmap, QPainter
import os
from bd_operate import db

class ProfilePage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.current_table = None
        self.setup_ui()

    def setup_ui(self):
        # Устанавливаем минимальный размер для окна
        self.setMinimumSize(1000, 700)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)

        # Заголовок
        title_layout = QHBoxLayout()

        # Иконка пользователя
        self.icon_label = QLabel()
        self.icon_label.setFixedSize(50, 50)
        self.icon_label.setStyleSheet("""
            QLabel {
                background-color: #ffffff;
                border-radius: 25px;
                border: 2px solid #000000;
            }
        """)
        self.load_logo()

        title_layout.addWidget(self.icon_label)
        # Кнопка возврата
        back_btn = QPushButton("← Назад к шифрованию")
        back_btn.clicked.connect(self.main_window.show_encryption_page)
        layout.addWidget(back_btn)

        # Заголовок
        title = QLabel("Личный кабинет")
        title.setStyleSheet("color: #ffffff; font-family: Arial; font-size: 18px; font-weight: bold;")
        title_layout.addWidget(title, stretch=1)
        layout.addLayout(title_layout)

        # Таблица с сообщениями (основное пространство)
        self.table_frame = QFrame()
        table_layout = QVBoxLayout(self.table_frame)

        # Выбор таблицы (только для админа)
        self.table_selector = QComboBox()
        self.table_selector.setFixedHeight(30)
        self.table_selector.currentTextChanged.connect(self.load_selected_table)
        table_layout.addWidget(self.table_selector)

        # Создаем область прокрутки для таблицы
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        # Таблица
        self.table_widget = QTableWidget()
        self.table_widget.verticalHeader().setVisible(False)
        # Устанавливаем стратегию растяжения заголовков
        self.table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table_widget.horizontalHeader().setStretchLastSection(True)
        
        # Увеличиваем размер строк для лучшего отображения кнопок
        self.table_widget.verticalHeader().setDefaultSectionSize(40)
        
        # Включаем горизонтальную прокрутку если нужно
        self.table_widget.setHorizontalScrollMode(QTableWidget.ScrollPerPixel)
        
        scroll_area.setWidget(self.table_widget)
        table_layout.addWidget(scroll_area)

        layout.addWidget(self.table_frame, stretch=1)

        # Кнопка возврата
        back_btn = QPushButton("← Назад к шифрованию")
        back_btn.setFixedHeight(35)
        back_btn.clicked.connect(self.main_window.show_encryption_page)
        layout.addWidget(back_btn)

    def load_logo(self):
        try:
            logo_paths = ["image1.png"]
            pixmap = None
            for path in logo_paths:
                if os.path.exists(path):
                    pixmap = QPixmap(path)
                    break

            if pixmap and not pixmap.isNull():
                pixmap = pixmap.scaled(46, 46, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
                result_pixmap = QPixmap(46, 46)
                result_pixmap.fill(Qt.transparent)

                painter = QPainter(result_pixmap)
                painter.setRenderHint(QPainter.Antialiasing)
                painter.setBrush(Qt.white)
                painter.drawEllipse(0, 0, 46, 46)
                painter.setCompositionMode(QPainter.CompositionMode_SourceIn)
                painter.drawPixmap(0, 0, pixmap)
                painter.end()

                self.icon_label.setPixmap(result_pixmap)
            else:
                self.create_placeholder_logo()
        except Exception as e:
            print(f"Error loading logo: {e}")
            self.create_placeholder_logo()

    def create_placeholder_logo(self):
        pixmap = QPixmap(46, 46)
        pixmap.fill(Qt.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(Qt.white)
        painter.drawEllipse(0, 0, 46, 46)

        painter.setPen(Qt.black)
        painter.setFont(QFont("Arial", 16))
        painter.drawText(15, 30, "L")

        painter.end()
        self.icon_label.setPixmap(pixmap)

    def update_user_info(self):
        """Обновляет данные в таблице"""
        user = self.main_window.app.current_user
        if user['role'] == 'admin':
            self.setup_admin_view()
        else:
            self.setup_user_view()

    def setup_user_view(self):
        """Настройка таблицы для обычного пользователя"""
        self.table_selector.setVisible(False)
        user = self.main_window.app.current_user
        messages = db.get_user_messages(user['user_id'])

        self.table_widget.setColumnCount(5)
        self.table_widget.setHorizontalHeaderLabels(["Номер", "Дата", "Пользователь", "Файл", "Действие"])
        self.table_widget.setRowCount(len(messages))

        # Устанавливаем ширину колонок
        self.table_widget.setColumnWidth(0, 80)   # Номер
        self.table_widget.setColumnWidth(1, 150)  # Дата
        self.table_widget.setColumnWidth(2, 150)  # Пользователь
        self.table_widget.setColumnWidth(3, 100)  # Файл
        self.table_widget.setColumnWidth(4, 120)  # Действие

        for row, message in enumerate(messages):
            self.table_widget.setItem(row, 0, QTableWidgetItem(str(message['message_number'])))
            self.table_widget.setItem(row, 1, QTableWidgetItem(message['created_at'].strftime('%Y-%m-%d %H:%M:%S')))
            self.table_widget.setItem(row, 2, QTableWidgetItem(user['username']))

            # Кнопка скачивания файла
            download_btn = QPushButton("Скачать")
            download_btn.setFixedSize(80, 30)
            download_btn.setStyleSheet("""
                QPushButton {
                    background-color: #007bff;
                    color: #ffffff;
                    border: 1px solid #0069d9;
                }
                QPushButton:hover {
                    background-color: #0069d9;
                }
            """)
            download_btn.clicked.connect(lambda _, path=message['file_path']: self.download_file(path))
            self.table_widget.setCellWidget(row, 3, download_btn)

            # Кнопка расшифровки (ЧЕРНАЯ)
            decrypt_btn = QPushButton("decrypt")
            decrypt_btn.setFixedSize(100, 30)
            decrypt_btn.setStyleSheet("""
                QPushButton {
                    background-color: #000000;
                    color: #ffffff;
                    border: 1px solid #333333;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #333333;
                }
            """)
            decrypt_btn.clicked.connect(lambda _, path=message['file_path'], user_id=user['user_id']: self.decrypt_message(path, user_id))
            self.table_widget.setCellWidget(row, 4, decrypt_btn)

    def setup_admin_view(self):
        """Настройка таблицы для админа"""
        self.table_selector.setVisible(True)
        tables = db.get_all_tables()
        self.table_selector.clear()
        self.table_selector.addItems(tables)
        if tables:
            self.current_table = tables[0]
            self.load_selected_table(tables[0])

    def load_selected_table(self, table_name):
        """Загружает данные выбранной таблицы с кнопками для админа"""
        if not table_name:
            return
        
        self.current_table = table_name
        columns, rows = db.get_table_data(table_name)

        # Полностью очищаем таблицу перед загрузкой новых данных
        self.table_widget.clear()
        self.table_widget.setRowCount(0)
        self.table_widget.setColumnCount(0)

        # Определяем структуру таблицы в зависимости от типа
        if table_name == "keys":
            # Для таблицы keys - данные + кнопки удаления и редактирования
            self.table_widget.setColumnCount(len(columns) + 2)
            header_labels = columns + ["Удалить", "Редактировать"]
            self.table_widget.setHorizontalHeaderLabels(header_labels)
            self.table_widget.setRowCount(len(rows))
            
            # Устанавливаем разумные ширины колонок
            for i in range(len(columns)):
                self.table_widget.setColumnWidth(i, 120)
            self.table_widget.setColumnWidth(len(columns), 80)     # Удалить
            self.table_widget.setColumnWidth(len(columns) + 1, 100) # Редактировать
            
            for row_idx, row in enumerate(rows):
                for col_idx, value in enumerate(row):
                    item = QTableWidgetItem(str(value))
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                    self.table_widget.setItem(row_idx, col_idx, item)

                # Кнопка "Удалить"
                delete_btn = QPushButton("Удалить")
                delete_btn.setFixedSize(70, 30)
                delete_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #dc3545;
                        color: #ffffff;
                        border: 1px solid #c82333;
                    }
                    QPushButton:hover {
                        background-color: #c82333;
                    }
                """)
                delete_btn.clicked.connect(lambda _, t=table_name, i=row[0]: self.delete_record(t, i))
                self.table_widget.setCellWidget(row_idx, len(columns), delete_btn)

                # Кнопка "Редактировать"
                edit_btn = QPushButton("Редактировать")
                edit_btn.setFixedSize(90, 30)
                edit_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #dc3545;
                        color: #ffffff;
                        border: 1px solid #c82333;
                    }
                    QPushButton:hover {
                        background-color: #c82333;
                    }
                """)
                edit_btn.clicked.connect(lambda _, t=table_name, i=row[0]: self.edit_record(t, i))
                self.table_widget.setCellWidget(row_idx, len(columns) + 1, edit_btn)
                    
        elif table_name == "cryptostash":
            # Для cryptostash - данные + кнопка скачивания вместо пути + кнопки удаления, редактирования и расшифровки
            self.table_widget.setColumnCount(len(columns) + 3)  # +3 для кнопок удаления, редактирования и расшифровки
            header_labels = columns.copy()
            # Заменяем заголовок для колонки с путем на "Файл"
            if "file_path" in header_labels:
                path_index = header_labels.index("file_path")
                header_labels[path_index] = "Файл"
            header_labels = header_labels + ["Удалить", "Редактировать", "Расшифровать"]
            self.table_widget.setHorizontalHeaderLabels(header_labels)
            self.table_widget.setRowCount(len(rows))
            
            # Устанавливаем разумные ширины колонок
            for i in range(len(columns)):
                if i < len(header_labels) and header_labels[i] == "Файл":
                    self.table_widget.setColumnWidth(i, 100)
                else:
                    self.table_widget.setColumnWidth(i, 120)
            self.table_widget.setColumnWidth(len(columns), 80)     # Удалить
            self.table_widget.setColumnWidth(len(columns) + 1, 100) # Редактировать
            self.table_widget.setColumnWidth(len(columns) + 2, 120) # Расшифровать
            
            for row_idx, row in enumerate(rows):
                for col_idx, value in enumerate(row):
                    # Для колонки с путем файла создаем кнопку скачивания
                    if columns[col_idx] == "file_path":
                        download_btn = QPushButton("Скачать PDF")
                        download_btn.setFixedSize(90, 30)
                        download_btn.setStyleSheet("""
                            QPushButton {
                                background-color: #007bff;
                                color: #ffffff;
                                border: 1px solid #0069d9;
                            }
                            QPushButton:hover {
                                background-color: #0069d9;
                            }
                        """)
                        download_btn.clicked.connect(lambda _, path=str(value): self.download_file(path))
                        self.table_widget.setCellWidget(row_idx, col_idx, download_btn)
                    else:
                        item = QTableWidgetItem(str(value))
                        item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                        self.table_widget.setItem(row_idx, col_idx, item)
                        
                # Кнопка "Удалить"
                delete_btn = QPushButton("Удалить")
                delete_btn.setFixedSize(70, 30)
                delete_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #dc3545;
                        color: #ffffff;
                        border: 1px solid #c82333;
                    }
                    QPushButton:hover {
                        background-color: #c82333;
                    }
                """)
                delete_btn.clicked.connect(lambda _, t=table_name, i=row[0]: self.delete_record(t, i))
                self.table_widget.setCellWidget(row_idx, len(columns), delete_btn)

                # Кнопка "Редактировать"
                edit_btn = QPushButton("Редактировать")
                edit_btn.setFixedSize(90, 30)
                edit_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #dc3545;
                        color: #ffffff;
                        border: 1px solid #c82333;
                    }
                    QPushButton:hover {
                        background-color: #c82333;
                    }
                """)
                edit_btn.clicked.connect(lambda _, t=table_name, i=row[0]: self.edit_record(t, i))
                self.table_widget.setCellWidget(row_idx, len(columns) + 1, edit_btn)

                # Кнопка "Расшифровать" (ЧЕРНАЯ)
                decrypt_btn = QPushButton("decrypt")
                decrypt_btn.setFixedSize(100, 30)
                decrypt_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #000000;
                        color: #ffffff;
                        border: 1px solid #333333;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background-color: #333333;
                    }
                """)
                # Получаем user_id из записи (предполагаем, что user_id находится во второй колонке)
                user_id = row[1] if len(row) > 1 else None
                file_path = None
                for i, col_name in enumerate(columns):
                    if col_name == "file_path":
                        file_path = str(row[i])
                        break
                
                if file_path and user_id:
                    decrypt_btn.clicked.connect(lambda _, path=file_path, uid=user_id: self.decrypt_message(path, uid))
                self.table_widget.setCellWidget(row_idx, len(columns) + 2, decrypt_btn)
                
        else:
            # Для всех остальных таблиц - данные + кнопки удаления и редактирования
            self.table_widget.setColumnCount(len(columns) + 2)
            self.table_widget.setHorizontalHeaderLabels(columns + ["Удалить", "Редактировать"])
            self.table_widget.setRowCount(len(rows))
            
            # Устанавливаем разумные ширины колонок
            for i in range(len(columns)):
                self.table_widget.setColumnWidth(i, 120)
            self.table_widget.setColumnWidth(len(columns), 80)     # Удалить
            self.table_widget.setColumnWidth(len(columns) + 1, 100) # Редактировать
            
            for row_idx, row in enumerate(rows):
                for col_idx, value in enumerate(row):
                    item = QTableWidgetItem(str(value))
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                    self.table_widget.setItem(row_idx, col_idx, item)

                # Кнопка "Удалить"
                delete_btn = QPushButton("Удалить")
                delete_btn.setFixedSize(70, 30)
                delete_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #dc3545;
                        color: #ffffff;
                        border: 1px solid #c82333;
                    }
                    QPushButton:hover {
                        background-color: #c82333;
                    }
                """)
                delete_btn.clicked.connect(lambda _, t=table_name, i=row[0]: self.delete_record(t, i))
                self.table_widget.setCellWidget(row_idx, len(columns), delete_btn)

                # Кнопка "Редактировать"
                edit_btn = QPushButton("Редактировать")
                edit_btn.setFixedSize(90, 30)
                edit_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #dc3545;
                        color: #ffffff;
                        border: 1px solid #c82333;
                    }
                    QPushButton:hover {
                        background-color: #c82333;
                    }
                """)
                edit_btn.clicked.connect(lambda _, t=table_name, i=row[0]: self.edit_record(t, i))
                self.table_widget.setCellWidget(row_idx, len(columns) + 1, edit_btn)

        # Обновляем таблицу
        self.table_widget.update()

    def decrypt_message(self, file_path, user_id):
        """Расшифровывает сообщение и показывает результат во всплывающем окне"""
        try:
            QMessageBox.information(self, "Расшифровка", "Начата расшифровка сообщения...")

            result = db.decrypt_message_from_file(file_path, user_id)

            if not result:
                QMessageBox.warning(self, "Ошибка", "Не удалось расшифровать сообщение")
                return

            dialog = QDialog(self)
            dialog.setWindowTitle("Результат расшифровки")
            dialog.setMinimumSize(700, 500)
            dialog_layout = QVBoxLayout(dialog)

            file_info = QLabel(f"Файл: {os.path.basename(file_path)}")
            file_info.setStyleSheet("font-weight: bold; color: #333; margin-bottom: 10px;")
            dialog_layout.addWidget(file_info)

            content_layout = QVBoxLayout()

            rsa_data = result.get('rsa_decrypted')
            kuzazz_data = result.get('kuzazz_decrypted')

            if rsa_data is not None and kuzazz_data is not None:
                # Оба типа данных присутствуют
                rsa_label = QLabel("RSA расшифровка:")
                rsa_label.setStyleSheet("font-weight: bold; color: #007bff; font-size: 12px;")
                content_layout.addWidget(rsa_label)

                rsa_text = QTextEdit()
                try:
                    if isinstance(rsa_data, str):
                        rsa_text.setPlainText(rsa_data)
                    else:
                        rsa_text.setPlainText(rsa_data.decode('utf-8'))
                except (UnicodeDecodeError, AttributeError):
                    hex_data = rsa_data.hex() if hasattr(rsa_data, 'hex') else str(rsa_data)
                    rsa_text.setPlainText(f"HEX данные:\n{hex_data}")

                rsa_text.setReadOnly(True)
                rsa_text.setMaximumHeight(150)
                content_layout.addWidget(rsa_text)

                kuzazz_label = QLabel("KUZAZZ расшифровка:")
                kuzazz_label.setStyleSheet("font-weight: bold; color: #28a745; font-size: 12px; margin-top: 10px;")
                content_layout.addWidget(kuzazz_label)

                kuzazz_text = QTextEdit()
                try:
                    if isinstance(kuzazz_data, str):
                        if all(c in '0123456789abcdefABCDEF' for c in kuzazz_data):
                            kuzazz_text.setPlainText(f"HEX данные:\n{kuzazz_data}")
                        else:
                            kuzazz_text.setPlainText(kuzazz_data)
                    else:
                        kuzazz_text.setPlainText(kuzazz_data.decode('utf-8'))
                except (UnicodeDecodeError, AttributeError):
                    hex_data = kuzazz_data.hex() if hasattr(kuzazz_data, 'hex') else str(kuzazz_data)
                    kuzazz_text.setPlainText(f"HEX данные:\n{hex_data}")

                kuzazz_text.setReadOnly(True)
                kuzazz_text.setMaximumHeight(150)
                content_layout.addWidget(kuzazz_text)

            elif rsa_data is not None:
                # Только RSA данные
                rsa_label = QLabel("RSA расшифровка:")
                rsa_label.setStyleSheet("font-weight: bold; color: #007bff; font-size: 12px;")
                content_layout.addWidget(rsa_label)

                rsa_text = QTextEdit()
                try:
                    if isinstance(rsa_data, str):
                        rsa_text.setPlainText(rsa_data)
                    else:
                        rsa_text.setPlainText(rsa_data.decode('utf-8'))
                except (UnicodeDecodeError, AttributeError):
                    hex_data = rsa_data.hex() if hasattr(rsa_data, 'hex') else str(rsa_data)
                    rsa_text.setPlainText(f"HEX данные:\n{hex_data}")

                rsa_text.setReadOnly(True)
                rsa_text.setMaximumHeight(150)
                content_layout.addWidget(rsa_text)

            elif kuzazz_data is not None:
                # Только KUZAZZ данные
                kuzazz_label = QLabel("KUZAZZ расшифровка:")
                kuzazz_label.setStyleSheet("font-weight: bold; color: #28a745; font-size: 12px;")
                content_layout.addWidget(kuzazz_label)

                kuzazz_text = QTextEdit()
                try:
                    if isinstance(kuzazz_data, str):
                        if all(c in '0123456789abcdefABCDEF' for c in kuzazz_data):
                            kuzazz_text.setPlainText(f"HEX данные:\n{kuzazz_data}")
                        else:
                            kuzazz_text.setPlainText(kuzazz_data)
                    else:
                        kuzazz_text.setPlainText(kuzazz_data.decode('utf-8'))
                except (UnicodeDecodeError, AttributeError):
                    hex_data = kuzazz_data.hex() if hasattr(kuzazz_data, 'hex') else str(kuzazz_data)
                    kuzazz_text.setPlainText(f"HEX данные:\n{hex_data}")

                kuzazz_text.setReadOnly(True)
                kuzazz_text.setMaximumHeight(150)
                content_layout.addWidget(kuzazz_text)

            else:
                # Нет данных для расшифровки
                no_data_label = QLabel("Не найдены данные для расшифровки")
                no_data_label.setStyleSheet("color: #dc3545; font-weight: bold;")
                content_layout.addWidget(no_data_label)

            dialog_layout.addLayout(content_layout)

            close_btn = QPushButton("Закрыть")
            close_btn.clicked.connect(dialog.close)
            dialog_layout.addWidget(close_btn)

            dialog.exec_()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Произошла ошибка при расшифровке: {str(e)}")



    def delete_record(self, table_name, record_id):
        """Удаляет запись из таблицы"""
        reply = QMessageBox.question(
            self,
            "Подтверждение удаления",
            f"Вы уверены, что хотите удалить запись с ID {record_id}?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            if db.delete_record(table_name, record_id):
                QMessageBox.information(self, "Успех", f"Запись с ID {record_id} удалена.")
                self.load_selected_table(table_name)
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось удалить запись.")

    def edit_record(self, table_name, record_id):
        """Открывает диалог редактирования записи"""
        columns, _ = db.get_table_data(table_name)
        if not columns:
            return

        self.cursor = db.conn.cursor()
        self.cursor.execute(f"SELECT * FROM {table_name} WHERE id = %s", (record_id,))
        row = self.cursor.fetchone()
        if not row:
            QMessageBox.warning(self, "Ошибка", "Запись не найдена.")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle(f"Редактирование записи {record_id}")
        dialog.setMinimumWidth(400)
        dialog_layout = QVBoxLayout(dialog)

        self.edit_fields = {}
        for col_idx, col_name in enumerate(columns):
            if col_name == "id":
                continue

            label = QLabel(col_name)
            edit = QLineEdit(str(row[col_idx]))
            self.edit_fields[col_name] = edit
            dialog_layout.addWidget(label)
            dialog_layout.addWidget(edit)

        save_btn = QPushButton("Сохранить")
        save_btn.clicked.connect(lambda: self.save_edited_record(table_name, record_id, dialog))
        dialog_layout.addWidget(save_btn)

        dialog.exec_()

    def save_edited_record(self, table_name, record_id, dialog):
        """Сохраняет отредактированную запись"""
        for col_name, edit in self.edit_fields.items():
            new_value = edit.text()
            if not db.update_record(table_name, record_id, col_name, new_value):
                QMessageBox.warning(self, "Ошибка", f"Не удалось обновить поле {col_name}.")
                return

        QMessageBox.information(self, "Успех", "Запись успешно обновлена.")
        dialog.close()
        self.load_selected_table(table_name)

    def download_file(self, file_path):
        """Скачивание файла по указанному пути"""
        if not os.path.exists(file_path):
            QMessageBox.warning(self, "Ошибка", "Файл не найден.")
            return

        save_path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить файл",
            os.path.basename(file_path),
            "PDF files (*.pdf)"
        )

        if save_path:
            try:
                import shutil
                shutil.copy2(file_path, save_path)
                QMessageBox.information(self, "Успех", f"Файл сохранен:\n{save_path}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл: {str(e)}")
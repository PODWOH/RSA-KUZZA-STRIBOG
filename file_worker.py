import os
import subprocess
from pathlib import Path
from datetime import datetime
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
import shutil
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from bd_operate import db

class FileWorker:
    def __init__(self):
        self.storage_dir = "filestorage"
        self.rust_kuznechik_dir = "Kuza"  
        self.create_directories()
    
    def create_directories(self):
        os.makedirs(self.storage_dir, exist_ok=True)
    
    def get_next_message_number(self, user_id):
        try:
            messages = db.get_user_messages(user_id)
            if not messages:
                return 1
            return max(msg['message_number'] for msg in messages) + 1
        except Exception as e:
            print(f"Ошибка при получении номера сообщения: {e}")
            return 1
    
    def generate_pdf_report_combined(self, username, user_id, original_text, rsa_encrypted, kuznechik_encrypted):
        try:
            message_number = self.get_next_message_number(user_id)
            filename = f"{username}_message_{message_number}.pdf"
            filepath = os.path.join(self.storage_dir, filename)

            c = canvas.Canvas(filepath, pagesize=A4)
            width, height = A4

            c.setTitle(f"CryptoApp Report for {username}")
            c.setAuthor("podwoh")
            c.setCreator("podwohcorporated")

            c.setFont("Courier", 16)
            c.drawString(50, height - 50, "CryptoApp SVO")

            c.setFont("Courier", 12)
            c.drawString(50, height - 80, f"user: {username}")
            c.drawString(50, height - 100, f"message_numb: {message_number}")
            c.drawString(50, height - 120, f"crated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

            y_position = height - 160

            c.setFont("Courier", 12)
            c.drawString(50, y_position, "RSA:")
            y_position -= 20
            c.setFont("Courier", 8) 
            rsa_hex = rsa_encrypted.hex()
            for line in self.wrap_text(rsa_hex, 100):
                if y_position < 100:
                    c.showPage()
                    y_position = height - 50
                    c.setFont("Courier", 8)
                c.drawString(50, y_position, line)
                y_position -= 12

            y_position -= 30
            c.setFont("Courier", 12)
            c.drawString(50, y_position, "KUZAZZ:")
            y_position -= 20
            c.setFont("Courier", 8)
            kuznechik_hex = kuznechik_encrypted
            for line in self.wrap_text(kuznechik_hex, 100):
                if y_position < 100:
                    c.showPage()
                    y_position = height - 50
                    c.setFont("Courier", 8)
                c.drawString(50, y_position, line)
                y_position -= 12

            c.setFont("Courier", 10)
            c.drawString(50, 50, "уууууууууууууууууууууууууууууу CryptoApp уууууууууууууууууууууууууууууу")

            c.save()
            print(f"PDF отчет создан: {filepath}")
            self.add_to_cryptostash(user_id, message_number, filepath)
            return filepath

        except Exception as e:
            print(f"Ошибка при создании PDF: {e}")
            return None



    def create_single_algorithm_pdf(self, username, user_id, original_text, rsa_encrypted, kuznechik_encrypted, algorithm):
        try:
            message_number = self.get_next_message_number(user_id)
            filename = f"{username}_{algorithm.lower()}_message_{message_number}.pdf"
            filepath = os.path.join(self.storage_dir, filename)

            c = canvas.Canvas(filepath, pagesize=A4)
            width, height = A4

            c.setTitle(f"CryptoApp Report for {username}")
            c.setAuthor("podwoh")
            c.setCreator("podwohcorporated")

            c.setFont("Courier", 16)
            c.drawString(50, height - 50, f"CryptoApp SVO {algorithm}")

            c.setFont("Courier", 12)
            c.drawString(50, height - 80, f"user: {username}")
            c.drawString(50, height - 100, f"message_numb: {message_number}")
            c.drawString(50, height - 120, f"amnam: {algorithm}")
            c.drawString(50, height - 140, f"created at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

            y_position = height - 180

            c.setFont("Courier", 12)
            c.drawString(50, y_position, f"{algorithm}:")
            y_position -= 20
            c.setFont("Courier", 8)
            if algorithm == "RSA":
                encrypted_hex = rsa_encrypted.hex()
            elif algorithm == "KUZAZZ":
                encrypted_hex = kuznechik_encrypted
            else:
                encrypted_hex = "Ошибка шифрования"

            for line in self.wrap_text(encrypted_hex, 100):
                if y_position < 100:
                    c.showPage()
                    y_position = height - 50
                    c.setFont("Courier", 8)
                c.drawString(50, y_position, line)
                y_position -= 12

            c.setFont("Courier", 10)
            c.drawString(50, 50, "уууууууууууууууууууууууууууууу CryptoApp уууууууууууууууууууууууууууууу")

            c.save()
            print(f"PDF отчет создан: {filepath}")
            self.add_to_cryptostash(user_id, message_number, filepath)
            return filepath

        except Exception as e:
            print(f"Ошибка при создании PDF: {e}")
            return None

    
    def wrap_text(self, text, max_length):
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
    
    def add_to_cryptostash(self, user_id, message_number, file_path):
        try:
            message_id = db.add_encrypted_message(user_id, message_number, file_path)
            if message_id:
                print(f"Запись добавлена в cryptostash: ID {message_id}")
                return True
            else:
                print("Ошибка при добавлении записи в cryptostash")
                return False
        except Exception as e:
            print(f"Ошибка при работе с БД: {e}")
            return False
    
    def encrypt_rsa_python(self, user_id, text_to_encrypt):
        try:
            keys = db.get_user_keys(user_id)
            if not keys:
                print("RSA ключи не найдены в базе данных")
                return None
            
            rsa_n = keys['rsa_n']
            rsa_e = keys['rsa_e']
            
            print(f" Используем RSA ключи пользователя {user_id}")
            print(f"   n: {rsa_n[:50]}...")
            print(f"   e: {rsa_e[:20]}...")

            from RSA import RSA
            rsa = RSA()
            
            n = int(rsa_n)
            e = int(rsa_e)
            
            print("Шифрование RSA через Python...")
            encrypted_text = RSA.encryptRSA(e, n, text_to_encrypt)
            
            print(f"Текст успешно зашифрован RSA")
            print(f"Размер зашифрованных данных: {len(encrypted_text)} символов")
            
            return encrypted_text
                
        except Exception as e:
            print(f"Ошибка при RSA шифровании: {e}")
            return None
    
    def encrypt_kuznechik_rust(self, user_id, text_to_encrypt):
        try:
            keys = db.get_user_keys(user_id)
            if not keys or not keys.get('k_kuza'):
                print("Ключ Кузнечика не найден в базе данных")
                return None
            
            kuznechik_key = keys['k_kuza']
            
            print(f"Используем ключ Кузнечика пользователя {user_id}")
            print(f"Ключ: {kuznechik_key[:50]}...")
            
            project_root = Path(__file__).parent.absolute()
            rust_dir = project_root / self.rust_kuznechik_dir

            input_file = rust_dir / "input.txt"
            key_file = rust_dir / "key.bin"
            output_file = rust_dir / "encrypted.bin"
            
            with open(input_file, 'w', encoding='utf-8') as f:
                f.write(text_to_encrypt)

            with open(key_file, 'wb') as f:
                key_bytes = bytes.fromhex(kuznechik_key)
                f.write(key_bytes)
            
            print("Запуск Rust шифрования Кузнечик...")

            result = subprocess.run(
                ["cargo", "run", "--", "encrypt"],
                cwd=rust_dir,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                print(f"Ошибка Rust шифрования: {result.stderr}")
                return None

            if os.path.exists(output_file):
                with open(output_file, 'rb') as f:
                    encrypted_data = f.read()
                
                encrypted_hex = encrypted_data.hex()
                print(f"Текст успешно зашифрован алгоритмом Кузнечик")
                print(f"Размер зашифрованных данных: {len(encrypted_data)} байт")
                
                self.cleanup_temp_files([input_file, key_file, output_file])
                
                return encrypted_hex
            else:
                print("Файл с зашифрованными данными не найден")
                return None
                
        except subprocess.TimeoutExpired:
            print("Таймаут при выполнении Rust шифрования")
            return None
        except Exception as e:
            print(f"Ошибка при шифровании Кузнечиком: {e}")
            return None
    
    def cleanup_temp_files(self, file_paths):
        for file_path in file_paths:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception as e:
                print(f"Не удалось удалить временный файл {file_path}: {e}")
    
    def encrypt_combined(self, username, user_id, text_to_encrypt):
        try:
            print(f"Начало комбинированного шифрования для пользователя {username}")
            
            rsa_encrypted = self.encrypt_rsa_python(user_id, text_to_encrypt)
            if not rsa_encrypted:
                print("Ошибка RSA шифрования")
                return None

            kuznechik_encrypted = self.encrypt_kuznechik_rust(user_id, text_to_encrypt)
            if not kuznechik_encrypted:
                print("Ошибка шифрования Кузнечиком")
                return None

            pdf_path = self.generate_pdf_report_combined(
                username, user_id, text_to_encrypt, 
                rsa_encrypted, kuznechik_encrypted
            )
            
            if pdf_path:
                print(f"Комбинированное шифрование завершено успешно!")
                print(f"PDF отчет: {pdf_path}")
                return {
                    'pdf_path': pdf_path,
                    'rsa_encrypted': rsa_encrypted,
                    'kuznechik_encrypted': kuznechik_encrypted
                }
            else:
                print("Ошибка создания PDF отчета")
                return None
                
        except Exception as e:
            print(f"Ошибка при комбинированном шифровании: {e}")
            return None
    
    def get_user_storage_stats(self, username):
        try:
            user_files = []
            total_size = 0
            
            for filename in os.listdir(self.storage_dir):
                if filename.startswith(username + "_"):
                    filepath = os.path.join(self.storage_dir, filename)
                    file_size = os.path.getsize(filepath)
                    user_files.append({
                        'filename': filename,
                        'size': file_size,
                        'created': datetime.fromtimestamp(os.path.getctime(filepath))
                    })
                    total_size += file_size
            
            return {
                'file_count': len(user_files),
                'total_size': total_size,
                'files': user_files
            }
            
        except Exception as e:
            print(f"Ошибка при получении статистики хранилища: {e}")
            return {'file_count': 0, 'total_size': 0, 'files': []}

file_worker = FileWorker()
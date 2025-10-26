import psycopg2
import hashlib
import sys
import os
import subprocess
import secrets
import string
from pathlib import Path
import re
import PyPDF2

class Database:
    def __init__(self, dbname="cryptopython", user="", password="", host="localhost", port="5432"):
        try:
            self.conn = psycopg2.connect(
                dbname=dbname,
                user=user,
                password=password,
                host=host,
                port=port
            )
            self.cursor = self.conn.cursor()
            print("Успешное подключение к базе данных")
        except Exception as e:
            print(f"Ошибка подключения к базе данных: {e}")
            sys.exit(1)
    
    def rsa_decrypt(self, encrypted_data_hex, n, d):
        """
        Выполняет расшифровку RSA данных
        """
        try:
            from RSA import RSA
            
            # Создаем объект RSA и устанавливаем ключи
            rsa = RSA()
            rsa.n = int(n)
            rsa.d = int(d)
            
            # Преобразуем hex данные в bytes
            encrypted_bytes = bytes.fromhex(encrypted_data_hex)
            
            # Выполняем расшифровку
            decrypted_message = rsa.decrypt(encrypted_bytes)
            
            # Пытаемся декодировать как текст
            try:
                if isinstance(decrypted_message, bytes):
                    return decrypted_message.decode('utf-8')
                return decrypted_message
            except UnicodeDecodeError:
                # Если не UTF-8, возвращаем как hex
                if isinstance(decrypted_message, bytes):
                    return decrypted_message.hex()
                return decrypted_message
                
        except Exception as e:
            print(f"Ошибка при расшифровке RSA: {e}")
            return None

    def run_rust_kuza_decrypt(self, encrypted_data_hex, key_hex):
        """
        Выполняет расшифровку данных с помощью Rust реализации Кузнечика.
        """
        try:
            project_root = Path(__file__).parent.absolute()
            rust_dir = project_root / "Kuza"

            # Создаем файлы с зашифрованными данными и ключом
            encrypted_file = rust_dir / "encrypted.bin"
            key_file = rust_dir / "key.bin"
            decrypted_file = rust_dir / "decrypted.txt"  # Изменил на .txt, если Rust так ожидает

            # Записываем зашифрованные данные (из hex в bytes)
            encrypted_bytes = bytes.fromhex(encrypted_data_hex)
            with open(encrypted_file, 'wb') as f:
                f.write(encrypted_bytes)

            # Записываем ключ (из hex в bytes)
            key_bytes = bytes.fromhex(key_hex)
            with open(key_file, 'wb') as f:
                f.write(key_bytes)

            # Запускаем процесс расшифровки
            result = subprocess.run(
                ["cargo", "run", "--", "decrypt"],
                cwd=rust_dir,
                capture_output=True,
                text=True
            )

            if result.returncode != 0:
                print(f"Ошибка при расшифровке Кузнечиком: {result.stderr}")
                return None

            # Читаем результат расшифровки из decrypted.txt
            if decrypted_file.exists():
                with open(decrypted_file, 'r') as f:  # Читаем как текст
                    decrypted_text = f.read().strip()
                return decrypted_text
            else:
                print("Файл decrypted.txt не найден")
                return None

        except Exception as e:
            print(f"Ошибка при запуске расшифровки Кузнечика: {e}")
            return None


    def decrypt_message_from_file(self, file_path, user_id):
        """
        Полная процедура расшифровки сообщения из PDF-файла.
        """
        try:
            # Парсим данные из PDF-файла
            parsed_data = self.parse_crypto_report(file_path)

            if not parsed_data['RSA'] and not parsed_data['KUZAZZ']:
                print("В файле не найдены данные для расшифровки")
                return None

            # Получаем ключи пользователя
            user_keys = self.get_user_keys(user_id)
            if not user_keys:
                print("Не удалось получить ключи пользователя")
                return None

            result = {
                'original_file': file_path,
                'rsa_decrypted': None,
                'kuzazz_decrypted': None
            }

            # Расшифровываем RSA данные, если они есть
            if parsed_data['RSA']:
                print("Расшифровка RSA данных...")
                rsa_decrypted = self.rsa_decrypt(
                    parsed_data['RSA'],
                    user_keys['rsa_n'],
                    user_keys['rsa_d']
                )
                result['rsa_decrypted'] = rsa_decrypted
                if rsa_decrypted:
                    print("RSA данные успешно расшифрованы")
                else:
                    print("Не удалось расшифровать RSA данные")

            # Расшифровываем KUZAZZ данные, если они есть
            print("\n ", parsed_data['KUZAZZ'])
            if parsed_data['KUZAZZ'] and user_keys['k_kuza']:
                print("Расшифровка KUZAZZ данных...")
                kuzazz_decrypted = self.run_rust_kuza_decrypt(
                    parsed_data['KUZAZZ'],
                    user_keys['k_kuza']
                )
                result['kuzazz_decrypted'] = kuzazz_decrypted
                if kuzazz_decrypted:
                    print("KUZAZZ данные успешно расшифрованы")
                else:
                    print("Не удалось расшифровать KUZAZZ данные")

            return result

        except Exception as e:
            print(f"Ошибка при расшифровке сообщения: {e}")
            return None


    def run_rust_stribog(self, password):
        try:
            project_root = Path(__file__).parent.absolute()
            rust_dir = project_root / "skebob" 

            password_hex = password.encode().hex()
            input_file = rust_dir / "test_message.txt"
            with open(input_file, 'w') as f:
                f.write(password_hex)
            
            result = subprocess.run(
                ["cargo", "run"],
                cwd=rust_dir,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                print(f" Ошибка stribog: {result.stderr}")
                return None
            
            hash_file = rust_dir / "hash.bin"
            if hash_file.exists():
                with open(hash_file, 'rb') as f:
                    hash_bytes = f.read()
                    
                hash_hex = hash_bytes.hex()
                print(f"Полученный хэш (hex): {hash_hex}")
                return hash_bytes.hex()
            else:
                print(" Файл hash.bin не найден")
                return None
                
        except Exception as e:
            print(f"Ошибка при запуске stribog: {e}")
            return None
    
    def run_rust_kuza_generate_key(self):
        try:
            project_root = Path(__file__).parent.absolute()
            rust_dir = project_root / "Kuza"
            
            result = subprocess.run(
                ["cargo", "run", "--", "generate-key"],
                cwd=rust_dir,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                print(f" Ошибка kuza: {result.stderr}")
                return None

            key_file = rust_dir / "key.bin"
            if key_file.exists():
                with open(key_file, 'rb') as f:
                    key_bytes = f.read()
                return key_bytes.hex()
            else:
                print(" Файл key.bin не найден")
                return None
                
        except Exception as e:
            print(f" Ошибка при запуске kuza: {e}")
            return None
    
    def generate_rsa_keys(self):
        try:
            from RSA import RSA
            rsa = RSA()

            n, e, d = rsa.generate_keys(16384)
 
            return str(n), str(e), str(d)
            
        except Exception as e:
            print(f" Ошибка при генерации RSA ключей: {e}")
    
    def user_exists(self, login):
        try:
            self.cursor.execute("SELECT id FROM users WHERE login = %s", (login,))
            return self.cursor.fetchone() is not None
        except Exception as e:
            print(f"Ошибка при проверке пользователя: {e}")
            return False
    
    def create_user(self, login, password, role="user"):
        try:
            if self.user_exists(login):
                print(f" Пользователь с логином '{login}' уже существует")
                return False
            
            print(f"Генерация хеша пароля для {login}...")
            password_hash = self.run_rust_stribog(password)

            
            # Генерируем RSA ключи
            print(f"Генерация RSA ключей для {login}...")
            rsa_n, rsa_e, rsa_d = self.generate_rsa_keys()
            
            print(f"Генерация ключа Кузнечика для {login}...")
            k_kuza = self.run_rust_kuza_generate_key()

            self.cursor.execute("""
                INSERT INTO users (role, login, password_hash, password_text)
                VALUES (%s, %s, %s, %s) RETURNING id
            """, (role, login, password_hash, password))
            
            user_id = self.cursor.fetchone()[0]
            
            self.cursor.execute("""
                INSERT INTO keys (user_id, rsa_n, rsa_d, rsa_e, k_kuza)
                VALUES (%s, %s, %s, %s, %s)
            """, (user_id, rsa_n, rsa_d, rsa_e, k_kuza))
            
            self.conn.commit()
            print(f" Создан пользователь: {login} (ID: {user_id}, роль: {role})")
            print(f"    RSA ключи сгенерированы")
            print(f"    Ключ Кузнечика сгенерирован")
            return user_id
            
        except Exception as e:
            print(f" Ошибка при создании пользователя {login}: {e}")
            self.conn.rollback()
            return False
    
    def create_admin_user(self):
        admin_password = "admin"
        return self.create_user("admin", admin_password, "admin")
    
    def create_guest_user(self):
        guest_password = "guest"
        return self.create_user("guest", guest_password, "guest")
    
    def get_user(self, login):
        try:
            self.cursor.execute("SELECT * FROM users WHERE login = %s", (login,))
            user = self.cursor.fetchone()
            if user:
                return {
                    'id': user[0],
                    'role': user[1],
                    'login': user[2],
                    'password_hash': user[3],
                    'password_text': user[4],
                    'created_at': user[5]
                }
            return None
        except Exception as e:
            print(f"Ошибка при получении пользователя: {e}")
            return None
    
    def get_user_keys(self, user_id):
        try:
            self.cursor.execute("""
                SELECT rsa_n, rsa_d, rsa_e, k_kuza 
                FROM keys 
                WHERE user_id = %s
            """, (user_id,))
            
            keys = self.cursor.fetchone()
            if keys:
                return {
                    'rsa_n': keys[0],
                    'rsa_d': keys[1],
                    'rsa_e': keys[2],
                    'k_kuza': keys[3]
                }
            return None
        except Exception as e:
            print(f"Ошибка при получении ключей: {e}")
            return None
    
    def verify_password(self, login, password):
        user = self.get_user(login)
        if user:
            input_hash = self.run_rust_stribog(password)
            if not input_hash:
                print(f" Ошибка при запуске ERROR")
                return None
            
            return user['password_hash'] == input_hash
        return False
    
    def add_encrypted_message(self, user_id, file_path):
        try:
            self.cursor.execute("""
                SELECT COALESCE(MAX(message_number), 0) + 1 
                FROM cryptostash 
                WHERE user_id = %s
            """, (user_id,))
            
            next_number = self.cursor.fetchone()[0]
            
            self.cursor.execute("""
                INSERT INTO cryptostash (user_id, message_number, file_path)
                VALUES (%s, %s, %s) RETURNING id
            """, (user_id, next_number, file_path))
            
            message_id = self.cursor.fetchone()[0]
            self.conn.commit()
            print(f" Добавлено зашифрованное сообщение №{next_number} для пользователя ID:{user_id}")
            return message_id
        except Exception as e:
            print(f"Ошибка при добавлении сообщения: {e}")
            self.conn.rollback()
            return None
    
    def add_encrypted_message(self, user_id, message_number, file_path):
        try:
            self.cursor.execute("""
                INSERT INTO cryptostash (user_id, message_number, file_path)
                VALUES (%s, %s, %s) RETURNING id
            """, (user_id, message_number, file_path))
            
            message_id = self.cursor.fetchone()[0]
            self.conn.commit()
            print(f"Добавлено зашифрованное сообщение №{message_number} для пользователя ID:{user_id}")
            return message_id
        except Exception as e:
            print(f"Ошибка при добавлении сообщения: {e}")
            self.conn.rollback()
            return None

    def get_user_messages(self, user_id):
        try:
            self.cursor.execute("""
                SELECT id, message_number, file_path, created_at 
                FROM cryptostash 
                WHERE user_id = %s 
                ORDER BY created_at DESC
            """, (user_id,))
            
            messages = []
            for row in self.cursor.fetchall():
                messages.append({
                    'id': row[0],
                    'message_number': row[1],
                    'file_path': row[2],
                    'created_at': row[3]
                })
            return messages
        except Exception as e:
            print(f"Ошибка при получении сообщений: {e}")
            return []
        
    def get_all_cryptostash(self):
        try:
            self.cursor.execute("""
                SELECT cs.id, u.login, cs.message_number, cs.file_path, cs.created_at
                FROM cryptostash cs
                JOIN users u ON cs.user_id = u.id
                ORDER BY cs.created_at DESC
            """)
            records = []
            for row in self.cursor.fetchall():
                records.append({
                    'id': row[0],
                    'username': row[1],
                    'message_number': row[2],
                    'file_path': row[3],
                    'created_at': row[4]
                })
            return records
        except Exception as e:
            print(f"Ошибка при получении всех записей cryptostash: {e}")
            return []

    def get_all_tables(self):
        try:
            self.cursor.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
            """)
            tables = [row[0] for row in self.cursor.fetchall()]
            return tables
        except Exception as e:
            print(f"Ошибка при получении списка таблиц: {e}")
            return []

    def get_table_data(self, table_name):
        try:
            self.cursor.execute(f"SELECT * FROM {table_name}")
            columns = [desc[0] for desc in self.cursor.description]
            rows = self.cursor.fetchall()
            return columns, rows
        except Exception as e:
            print(f"Ошибка при получении данных из таблицы {table_name}: {e}")
            return [], []

    
    def get_all_users(self):
        try:
            self.cursor.execute("SELECT id, role, login, created_at FROM users ORDER BY id")
            users = []
            for row in self.cursor.fetchall():
                users.append({
                    'id': row[0],
                    'role': row[1],
                    'login': row[2],
                    'created_at': row[3]
                })
            return users
        except Exception as e:
            print(f"Ошибка при получении списка пользователей: {e}")
            return []
        
    def delete_record(self, table_name, record_id):
        try:
            self.cursor.execute(f"DELETE FROM {table_name} WHERE id = %s", (record_id,))
            self.conn.commit()
            print(f"Запись с ID {record_id} удалена из таблицы {table_name}")
            return True
        except Exception as e:
            print(f"Ошибка при удалении записи: {e}")
            self.conn.rollback()
            return False

    def update_record(self, table_name, record_id, column_name, new_value):
        try:
            self.cursor.execute(f"UPDATE {table_name} SET {column_name} = %s WHERE id = %s", (new_value, record_id))
            self.conn.commit()
            print(f"Запись с ID {record_id} обновлена в таблице {table_name}")
            return True
        except Exception as e:
            print(f"Ошибка при обновлении записи: {e}")
            self.conn.rollback()
            return False


    def parse_crypto_report(self, file_path):
        """
        Извлекает текст из PDF-файла и парсит блоки RSA и KUZAZZ.
        """
        result = {
            'RSA': None,
            'KUZAZZ': None
        }

        # Извлекаем текст из PDF
        text = ""
        try:
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text()
        except Exception as e:
            print(f"Ошибка при извлечении текста из PDF: {e}")
            return result

        # Нормализуем текст: убираем лишние пробелы и переносы строк
        text = re.sub(r'\s+', ' ', text).strip()
            # Убираем ненужные символы, такие как ■ и CryptoApp
        text = re.sub(r'[■]+', '', text)
        text = text.replace('CryptoApp', '').strip()

        # Парсим блок RSA
        rsa_match = re.search(r'RSA:\s*([a-f0-9\s]+?)(?=\s*KUZAZZ:|\Z)', text, re.IGNORECASE)
        if not rsa_match:
            rsa_start = text.find("RSA:")
            if rsa_start == -1:
                rsa_start = text.find("## RSA:")

            if rsa_start != -1:
                rsa_data_start = rsa_start + len("RSA:")
                if text[rsa_start:rsa_start + 3] == "## ":
                    rsa_data_start = rsa_start + len("## RSA:")

                
                rsa_end = text.find("<END OF DOCUMENT>", rsa_data_start)
                if rsa_end == -1:
                    rsa_end = len(text)

                rsa_data = text[rsa_data_start:rsa_end].strip()

                
                rsa_lines = rsa_data.split('\n')
                if len(rsa_lines) > 1:
                    rsa_lines = rsa_lines[:-2]  
                rsa_data = ''.join(rsa_lines)

                
                rsa_data = re.sub(r'\s+', '', rsa_data)
                result['RSA'] = rsa_data
                print("\nRSA данные:", result['RSA'])
        else:
            rsa_data = rsa_match.group(1)
            rsa_data = re.sub(r'\s+', '', rsa_data)
            result['RSA'] = rsa_data
            print("\n1", result['RSA'])

        # Парсим блок KUZAZZ
        kuzazz_start = text.find("KUZAZZ:")
        if kuzazz_start == -1:
            kuzazz_start = text.find("## KUZAZZ:")

        if kuzazz_start != -1:
            kuzazz_data_start = kuzazz_start + len("KUZAZZ:")
            if text[kuzazz_start:kuzazz_start + 3] == "## ":
                kuzazz_data_start = kuzazz_start + len("## KUZAZZ:")

            kuzazz_end = text.find("<END OF DOCUMENT>", kuzazz_data_start)
            if kuzazz_end == -1:
                kuzazz_end = len(text)

            kuzazz_data = text[kuzazz_data_start:kuzazz_end].strip()

            
            kuzazz_lines = kuzazz_data.split('\n')
            if len(kuzazz_lines) > 1:
                kuzazz_lines = kuzazz_lines[:-2]  
            kuzazz_data = ''.join(kuzazz_lines)

            
            kuzazz_data = re.sub(r'\s+', '', kuzazz_data)
            result['KUZAZZ'] = kuzazz_data
            print("\nKUZAZZ данные:", result['KUZAZZ'])

        
        return result



    def close(self):
        self.cursor.close()
        self.conn.close()
        print(" Соединение с базой данных закрыто")

db = Database()

def initialize_default_users():
    print("\n Инициализация стандартных пользователей...")
    
    
    if not db.user_exists("admin"):
        db.create_admin_user()
    else:
        print(" Пользователь admin уже существует")
    
    if not db.user_exists("guest"):
        db.create_guest_user()
    else:
        print(" Пользователь guest уже существует")

def test_database_functions():
    print("\ Тестирование функций базы данных...")

    print("\n1. Проверка существующих пользователей:")
    users = db.get_all_users()
    for user in users:
        print(f"   👤 {user['login']} (ID: {user['id']}, роль: {user['role']})")

        keys = db.get_user_keys(user['id'])
        if keys:
            print(f"       RSA n: {keys['rsa_n'][:50]}...")
            print(f"       RSA e: {keys['rsa_e'][:20]}...")
            print(f"       RSA d: {keys['rsa_d'][:50]}...")
            print(f"       Kuza: {keys['k_kuza'][:50]}...")
    

    print("\n2. Тест аутентификации:")
    test_cases = [
        ("admin", "admin", True),
        ("admin", "wrong_password", False),
        ("guest", "guest", True),
    ]
    
    for login, password, should_work in test_cases:
        result = db.verify_password(login, password)
        status = " Успех" if result == should_work else " Ошибка"
        print(f"   {login}/{password}: {result} ({status})")

def main():
    """
    Тестовая функция для декодирования сообщения из файла
    """
    print("=== ТЕСТОВОЕ ДЕКОДИРОВАНИЕ СООБЩЕНИЯ ===")
    
    # Создаем экземпляр базы данных
    test_db = Database()
    
    try:
        # Запрашиваем путь к файлу у пользователя
        file_path = "admin_rsa_message_19.pdf"
        
        if not os.path.exists(file_path):
            print(f"Ошибка: Файл '{file_path}' не найден")
            return
        
        # Запрашиваем ID пользователя
        user_id = 1
        
        
        print(f"\nНачинаем расшифровку файла: {file_path}")
        print(f"ID пользователя: {user_id}")
        print("-" * 50)
        
        # Выполняем расшифровку
        result = test_db.decrypt_message_from_file(file_path, user_id)
        
        if not result:
            print("❌ Расшифровка не удалась")
            return
        
        print("✅ Расшифровка завершена успешно!")
        print("\n" + "="*50)
        print("РЕЗУЛЬТАТЫ РАСШИФРОВКИ:")
        print("="*50)
        
        # Выводим информацию о файле
        print(f"Файл: {os.path.basename(file_path)}")
        print(f"Полный путь: {file_path}")
        print("-" * 50)
        
        # Выводим результаты RSA расшифровки
        if result['rsa_decrypted']:
            print("\n🔐 RSA РАСШИФРОВКА:")
            print("-" * 30)
            rsa_data = result['rsa_decrypted']
            print("\nRSA РАСШИФРОВКА:", rsa_data)
            
        else:
            print("\n❌ RSA данные не найдены или не удалось расшифровать")
        
        # Выводим результаты KUZAZZ расшифровки
        if result['kuzazz_decrypted']:
            print("\n🔐 KUZAZZ РАСШИФРОВКА:")
            print("-" * 30)
            kuzazz_data = result['kuzazz_decrypted']
            print("\nKUZAZZ РАСШИФРОВКА:", kuzazz_data)
            

        else:
            print("\n❌ KUZAZZ данные не найдены или не удалось расшифровать")
        
        
            
    except Exception as e:
        print(f"\n❌ Ошибка при выполнении тестовой расшифровки: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Закрываем соединение с базой данных
        test_db.close()
        print("\n" + "="*50)
        print("Тестирование завершено")


# Пример использования для быстрого тестирования парсера
if __name__ == "__main__":
    main()



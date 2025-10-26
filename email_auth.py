# email_auth.py
import smtplib
import secrets
import string
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from PyQt5.QtCore import QTimer, QObject, pyqtSignal

class EmailAuth(QObject):
    code_verified = pyqtSignal(bool)
    
    def __init__(self):
        super().__init__()
        self.pending_codes = {}
        self.smtp_config = {
            'smtp_server': 'smtp.mail.ru',
            'smtp_port': 587,
            'sender_email': '',  
            'sender_password': ''   
        }
    
    def generate_verification_code(self):
        return ''.join(secrets.choice(string.digits) for _ in range(6))
    
    def send_verification_code(self, email):
        try:
            code = self.generate_verification_code()
            self.pending_codes[email] = code
            
            subject = 'Код подтверждения для CryptoApp'
            message = f'Ваш код подтверждения: {code}'
            body = f"""
                Код подтверждения для CryptoApp

                Ваш код подтверждения: {code}

                Код действителен в течение 10 минут.

                Если вы не запрашивали этот код, проигнорируйте это письмо.
            """
            
            self.send_email(
                to_email=email,
                subject=subject,
                message=message,
                body=body
            )
            
            QTimer.singleShot(600000, lambda: self.pending_codes.pop(email, None))
            
            return True
            
        except Exception as e:
            print(f"Ошибка отправки email: {e}")
            return False
        


    def send_email(self, to_email, subject, message, body):
        smtp_server = 'smtp.mail.ru'
        smtp_port = 587  
        smtp_username = self.smtp_config['sender_email']
        smtp_password = self.smtp_config['sender_password']

        msg = MIMEMultipart()
        msg['From'] = smtp_username
        msg['To'] = to_email
        msg['Subject'] = subject
        
        msg.attach(MIMEText(message, 'plain'))
        msg.attach(MIMEText(body, 'plain'))
            
        try:
                server = smtplib.SMTP(smtp_server, smtp_port)
                server.starttls()
                server.login(smtp_username, smtp_password)
                text = msg.as_string()
                server.sendmail(smtp_username, to_email, text)
                server.quit()
                print(f"Письмо отправлено на {to_email}")
        except Exception as e:
                print(f"Ошибка отправки: {e}")





    def verify_code(self, email, code):
        stored_code = self.pending_codes.get(email)
        if stored_code and stored_code == code:
            self.pending_codes.pop(email, None)
            return True
        return False


email_auth = EmailAuth()
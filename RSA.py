import random
from sympy import isprime, randprime
import math
import sys

class RSA:
    def __init__(self):
        self.n = 0
        self.e = 0
        self.d = 0
        sys.set_int_max_str_digits(200000)
    
    def generate_keys(self, bits=1024):
        sys.set_int_max_str_digits(100000)
        
        p = randprime(2**(bits//2 - 1), 2**(bits//2) - 1)
        q = randprime(2**(bits//2 - 1), 2**(bits//2) - 1)
        
        self.n = p * q
        phi = (p - 1) * (q - 1)
        
        # e - публичная экспонента
        self.e = 65537
        while math.gcd(self.e, phi) != 1:
            self.e = random.randint(2, phi - 1)
        
        # d - приватная экспонента
        self.d = pow(self.e, -1, phi)
        
        return self.n, self.e, self.d
    
    def save_keys(self, public_file='public_key.txt', private_file='private_key.txt'):
        with open(public_file, 'w') as f:
            f.write(f"n={self.n}\n")
            f.write(f"e={self.e}\n")
        
        with open(private_file, 'w') as f:
            f.write(f"n={self.n}\n")
            f.write(f"d={self.d}\n")
        
        print(f"Ключи: {public_file}, {private_file}")
    
    def load_public_key(self, filename):
        with open(filename, 'r') as f:
            lines = f.readlines()
        
        self.n = int(lines[0].split('=')[1].strip())
        self.e = int(lines[1].split('=')[1].strip())
    
    def load_private_key(self, filename):
        with open(filename, 'r') as f:
            lines = f.readlines()
        
        self.n = int(lines[0].split('=')[1].strip())
        self.d = int(lines[1].split('=')[1].strip())
    
    def encrypt(self, message):
        message_int = int.from_bytes(message.encode('utf-8'), 'big')
        encrypted_int = pow(message_int, self.e, self.n)
        return encrypted_int.to_bytes((encrypted_int.bit_length() + 7) // 8, 'big')
    
    def encryptRSA(e, n, message):
        message_int = int.from_bytes(message.encode('utf-8'), 'big')
        encrypted_int = pow(message_int, e, n)
        return encrypted_int.to_bytes((encrypted_int.bit_length() + 7) // 8, 'big')
    
    
    def decrypt(self, encrypted_data):
        encrypted_int = int.from_bytes(encrypted_data, 'big')
        decrypted_int = pow(encrypted_int, self.d, self.n)
        decrypted_bytes = decrypted_int.to_bytes((decrypted_int.bit_length() + 7) // 8, 'big')
        return decrypted_bytes.decode('utf-8')
    
    def encrypt_file(self, input_file, output_file):
        with open(input_file, 'r', encoding='utf-8') as f:
            message = f.read()
        
        encrypted_data = self.encrypt(message)
        
        with open(output_file, 'wb') as f:
            f.write(encrypted_data)
    
    def decrypt_file(self, input_file, output_file):
        with open(input_file, 'rb') as f:
            encrypted_data = f.read()
        
        decrypted_message = self.decrypt(encrypted_data)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(decrypted_message)

    
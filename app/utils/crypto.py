from cryptography.fernet import Fernet
from flask import current_app

def get_fernet():
    """Retrieves Fernet cipher suite using configuration encryption key."""
    key = current_app.config['ENCRYPTION_KEY']
    # Fernet expects a bytes key, so we encode if it's a string
    return Fernet(key.encode() if isinstance(key, str) else key)

def encrypt_password(password: str) -> str:
    """Encrypts a plaintext password to a cipher string."""
    if not password:
        return ""
    f = get_fernet()
    return f.encrypt(password.encode()).decode()

def decrypt_password(cipher_text: str) -> str:
    """Decrypts a cipher string back to a plaintext password."""
    if not cipher_text:
        return ""
    f = get_fernet()
    # Fernet.decrypt accepts bytes or string, returns bytes
    return f.decrypt(cipher_text.encode() if isinstance(cipher_text, str) else cipher_text).decode()

"""
Cryptographic utilities for the Vault GUI application.

This module provides encryption and decryption functions using AES-CFB mode
with Scrypt key derivation. It maintains compatibility with the CLI version
by using the same encryption parameters and salt.
"""

import os
from base64 import urlsafe_b64encode, urlsafe_b64decode
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Fixed salt - should be stored securely in a real application
SALT = b"some_salt"


def derive_key(password: str) -> bytes:
    """
    Derive encryption key from master password using Scrypt.

    Args:
        password: Master password string

    Returns:
        32-byte encryption key
    """
    kdf = Scrypt(salt=SALT, length=32, n=2**14, r=8, p=1, backend=default_backend())
    return kdf.derive(password.encode())


def encrypt(data: str, key: bytes) -> str:
    """
    Encrypt string data using AES-CFB mode.

    Args:
        data: Plain text string to encrypt
        key: 32-byte encryption key

    Returns:
        Base64-encoded encrypted string
    """
    iv = os.urandom(16)
    cipher = Cipher(algorithms.AES(key), modes.CFB(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    encrypted_data = encryptor.update(data.encode()) + encryptor.finalize()
    return urlsafe_b64encode(iv + encrypted_data).decode("utf-8")


def decrypt(token: str, key: bytes) -> str:
    """
    Decrypt encrypted string data.

    Args:
        token: Base64-encoded encrypted string
        key: 32-byte encryption key

    Returns:
        Decrypted plain text string
    """
    token_bytes = urlsafe_b64decode(token)
    iv = token_bytes[:16]
    encrypted_data = token_bytes[16:]
    cipher = Cipher(algorithms.AES(key), modes.CFB(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    decrypted_data = decryptor.update(encrypted_data) + decryptor.finalize()
    return decrypted_data.decode("utf-8")


def validate_master_password(password: str, test_data: str = None) -> bool:
    """
    Validate master password by attempting to decrypt test data.

    Args:
        password: Master password to validate
        test_data: Optional encrypted test data to decrypt

    Returns:
        True if password is valid, False otherwise
    """
    try:
        key = derive_key(password)
        if test_data:
            # Try to decrypt the test data
            decrypt(test_data, key)
        return True
    except Exception:
        return False

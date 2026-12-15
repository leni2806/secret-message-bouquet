import re

def normalize_text(text: str) -> str:
    """Membersihkan teks agar hanya berisi huruf alfabet A-Z kapital."""
    return re.sub(r'[^A-Za-z]', '', text).upper()

def vigenere_encrypt(plaintext: str, key: str) -> str:
    clean_text = normalize_text(plaintext)
    clean_key = normalize_text(key)
    
    if not clean_key:
        raise ValueError("Kunci rahasia harus mengandung minimal 1 huruf alfabet (A-Z)!")
    if not clean_text:
        raise ValueError("Pesan rahasia harus mengandung minimal 1 huruf alfabet (A-Z)!")

    ciphertext = []
    key_len = len(clean_key)
    
    for i, char in enumerate(clean_text):
        p_val = ord(char) - ord('A')
        k_val = ord(clean_key[i % key_len]) - ord('A')
        c_val = (p_val + k_val) % 26
        ciphertext.append(chr(c_val + ord('A')))
        
    return ''.join(ciphertext)

def vigenere_decrypt(ciphertext: str, key: str) -> str:
    clean_cipher = normalize_text(ciphertext)
    clean_key = normalize_text(key)
    
    if not clean_key:
        raise ValueError("Kunci rahasia harus mengandung minimal 1 huruf alfabet (A-Z)!")

    plaintext = []
    key_len = len(clean_key)
    
    for i, char in enumerate(clean_cipher):
        c_val = ord(char) - ord('A')
        k_val = ord(clean_key[i % key_len]) - ord('A')
        p_val = (c_val - k_val + 26) % 26
        plaintext.append(chr(p_val + ord('A')))
        
    return ''.join(plaintext)
from Crypto.Cipher import AES
import hashlib

def encrypt(raw, key):
    cipher = AES.new(key.encode(), AES.MODE_GCM)  # Create a cipher object to encrypt data
    ciphertext, tag = cipher.encrypt_and_digest(raw.encode())
    encryptedText = (cipher.nonce + ciphertext + tag).hex()
    return encryptedText


def decrypt(enc, key):
    enc = bytes.fromhex(enc)
    nonce = enc[:AES.block_size]
    ciphertext = enc[16:-16]
    tag = enc[-16:]
    cipher = AES.new(key.encode(), AES.MODE_GCM, nonce=nonce)
    plaintext = cipher.decrypt_and_verify(ciphertext, tag)
    return plaintext

import base64
import struct
import socket
from Crypto.Cipher import AES
from .exceptions import DecryptionError, EncryptionError
from .logging_config import get_logger

logger = get_logger(__name__)


class WXBizMsgCrypt:
    def __init__(self, token: str, encoding_aes_key: str, corp_id: str):
        self.token = token
        self.corp_id = corp_id
        
        if len(encoding_aes_key) != 43:
            raise ValueError(f"Invalid AES key length: {len(encoding_aes_key)}")
        
        self.key = base64.b64decode(encoding_aes_key + "=")
        self.iv = self.key[:16]
    
    def _pkcs7_pad(self, data: bytes) -> bytes:
        block_size = 32
        padding_length = block_size - len(data) % block_size
        padding = bytes([padding_length] * padding_length)
        return data + padding
    
    def _pkcs7_unpad(self, data: bytes) -> bytes:
        padding_length = data[-1]
        if padding_length < 1 or padding_length > 32:
            raise ValueError("Invalid PKCS7 padding")
        return data[:-padding_length]
    
    def decrypt(self, encrypt_text: str) -> tuple[str, str]:
        try:
            cipher_text = base64.b64decode(encrypt_text)
            
            cipher = AES.new(self.key, AES.MODE_CBC, self.iv)
            decrypted = cipher.decrypt(cipher_text)
            
            unpadded = self._pkcs7_unpad(decrypted)
            
            msg_len = struct.unpack("!I", unpadded[16:20])[0]
            msg_content = unpadded[20:20 + msg_len].decode("utf-8")
            from_corp_id = unpadded[20 + msg_len:].decode("utf-8")
            
            if from_corp_id != self.corp_id:
                error_msg = f"Corp ID mismatch: expected={self.corp_id}, got={from_corp_id}"
                logger.error(error_msg)
                raise DecryptionError(error_msg)
            
            logger.debug(f"Successfully decrypted message")
            return msg_content, from_corp_id
        
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise DecryptionError(f"Failed to decrypt message: {e}") from e
    
    def encrypt(self, plaintext: str, nonce: str = None) -> str:
        try:
            import random
            import string
            
            if nonce is None:
                nonce = "".join(
                    random.choices(string.ascii_letters + string.digits, k=16)
                )
            
            plaintext_bytes = plaintext.encode("utf-8")
            corp_id_bytes = self.corp_id.encode("utf-8")
            
            msg_len = struct.pack("!I", len(plaintext_bytes))
            
            data = nonce.encode("utf-8") + msg_len + plaintext_bytes + corp_id_bytes
            
            padded = self._pkcs7_pad(data)
            
            cipher = AES.new(self.key, AES.MODE_CBC, self.iv)
            encrypted = cipher.encrypt(padded)
            
            encrypted_text = base64.b64encode(encrypted).decode("utf-8")
            
            logger.debug(f"Successfully encrypted message")
            return encrypted_text
        
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise EncryptionError(f"Failed to encrypt message: {e}") from e


def decrypt_message(token: str, encoding_aes_key: str, corp_id: str, encrypt_text: str) -> str:
    crypto = WXBizMsgCrypt(token, encoding_aes_key, corp_id)
    msg_content, _ = crypto.decrypt(encrypt_text)
    return msg_content


def encrypt_message(token: str, encoding_aes_key: str, corp_id: str, plaintext: str, nonce: str = None) -> str:
    crypto = WXBizMsgCrypt(token, encoding_aes_key, corp_id)
    return crypto.encrypt(plaintext, nonce)

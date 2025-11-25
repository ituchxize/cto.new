from typing import Optional, Tuple, Any
from ..dispatcher import MessageDispatcher
from ..crypto import WXBizMsgCrypt
from ..exceptions import VerificationError, DecryptionError, MessageParseError
from ..logging_config import get_logger

logger = get_logger(__name__)


class WeComCallbackHandler:
    def __init__(
        self,
        token: str,
        encoding_aes_key: str,
        corp_id: str,
        dispatcher: Optional[MessageDispatcher] = None
    ):
        self.token = token
        self.encoding_aes_key = encoding_aes_key
        self.corp_id = corp_id
        self.crypto = WXBizMsgCrypt(token, encoding_aes_key, corp_id)
        
        if dispatcher is None:
            dispatcher = MessageDispatcher(token, encoding_aes_key, corp_id)
        
        self.dispatcher = dispatcher
    
    def handle_verification(
        self,
        msg_signature: str,
        timestamp: str,
        nonce: str,
        echostr: str
    ) -> Tuple[str, int]:
        try:
            logger.info("Handling verification request")
            decrypted, _ = self.crypto.decrypt(echostr)
            logger.info("Verification successful")
            return decrypted, 200
        except Exception as e:
            logger.error(f"Verification failed: {e}")
            return f"Verification failed: {str(e)}", 400
    
    def handle_message(
        self,
        msg_signature: str,
        timestamp: str,
        nonce: str,
        post_data: str
    ) -> Tuple[str, int]:
        try:
            logger.info("Handling message request")
            
            import xml.etree.ElementTree as ET
            root = ET.fromstring(post_data)
            encrypt_elem = root.find("Encrypt")
            
            if encrypt_elem is None or encrypt_elem.text is None:
                logger.error("No Encrypt element found in request")
                return "Invalid request format", 400
            
            encrypt_text = encrypt_elem.text
            
            result = self.dispatcher.handle_request(
                signature=msg_signature,
                timestamp=timestamp,
                nonce=nonce,
                encrypt_text=encrypt_text,
                validate_time=True
            )
            
            if result is None:
                logger.info("No handler result, returning success")
                return "success", 200
            
            if isinstance(result, str):
                return result, 200
            
            return "success", 200
        
        except VerificationError as e:
            logger.error(f"Verification failed: {e}")
            return f"Verification failed: {str(e)}", 401
        except (DecryptionError, MessageParseError) as e:
            logger.error(f"Message processing failed: {e}")
            return f"Processing failed: {str(e)}", 400
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return f"Internal error: {str(e)}", 500


__all__ = [
    "WeComCallbackHandler",
]

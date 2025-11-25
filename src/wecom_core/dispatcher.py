from typing import Callable, Dict, Optional, Any
from .models import BaseMessage, EventMessage, MessageRegistry, parse_xml_message
from .crypto import WXBizMsgCrypt
from .verification import verify_request
from .logging_config import get_logger

logger = get_logger(__name__)

MessageHandler = Callable[[BaseMessage], Any]


class MessageDispatcher:
    def __init__(
        self,
        token: str,
        encoding_aes_key: str,
        corp_id: str,
        message_registry: Optional[MessageRegistry] = None
    ):
        self.token = token
        self.corp_id = corp_id
        self.crypto = WXBizMsgCrypt(token, encoding_aes_key, corp_id)
        self.message_registry = message_registry
        
        self._message_handlers: Dict[str, MessageHandler] = {}
        self._event_handlers: Dict[str, MessageHandler] = {}
        self._default_handler: Optional[MessageHandler] = None
        self._pre_handlers: list[Callable[[BaseMessage], Any]] = []
        self._post_handlers: list[Callable[[BaseMessage, Any], Any]] = []
    
    def register_message_handler(self, msg_type: str, handler: MessageHandler):
        logger.info(f"Registering message handler for type: {msg_type}")
        self._message_handlers[msg_type] = handler
    
    def register_event_handler(self, event_type: str, handler: MessageHandler):
        logger.info(f"Registering event handler for type: {event_type}")
        self._event_handlers[event_type] = handler
    
    def register_default_handler(self, handler: MessageHandler):
        logger.info("Registering default handler")
        self._default_handler = handler
    
    def add_pre_handler(self, handler: Callable[[BaseMessage], Any]):
        logger.info("Adding pre-handler hook")
        self._pre_handlers.append(handler)
    
    def add_post_handler(self, handler: Callable[[BaseMessage, Any], Any]):
        logger.info("Adding post-handler hook")
        self._post_handlers.append(handler)
    
    def message_handler(self, msg_type: str):
        def decorator(func: MessageHandler):
            self.register_message_handler(msg_type, func)
            return func
        return decorator
    
    def event_handler(self, event_type: str):
        def decorator(func: MessageHandler):
            self.register_event_handler(event_type, func)
            return func
        return decorator
    
    def default_handler(self):
        def decorator(func: MessageHandler):
            self.register_default_handler(func)
            return func
        return decorator
    
    def verify_and_decrypt(
        self,
        signature: str,
        timestamp: str,
        nonce: str,
        encrypt_text: str,
        validate_time: bool = True
    ) -> str:
        verify_request(
            self.token,
            timestamp,
            nonce,
            signature,
            encrypt_text,
            validate_time=validate_time
        )
        
        msg_content, _ = self.crypto.decrypt(encrypt_text)
        
        logger.info("Successfully verified and decrypted message")
        return msg_content
    
    def dispatch(self, message: BaseMessage) -> Any:
        for pre_handler in self._pre_handlers:
            try:
                pre_handler(message)
            except Exception as e:
                logger.error(f"Pre-handler error: {e}")
        
        handler = None
        handler_type = "default"
        
        if message.msg_type == "event" and isinstance(message, EventMessage):
            handler = self._event_handlers.get(message.event)
            handler_type = f"event:{message.event}"
        
        if handler is None:
            handler = self._message_handlers.get(message.msg_type)
            handler_type = f"message:{message.msg_type}"
        
        if handler is None:
            handler = self._default_handler
            handler_type = "default"
        
        if handler is None:
            logger.warning(f"No handler found for message type: {message.msg_type}")
            return None
        
        logger.info(f"Dispatching to handler: {handler_type}")
        
        try:
            result = handler(message)
        except Exception as e:
            logger.error(f"Handler error for {handler_type}: {e}")
            raise
        
        for post_handler in self._post_handlers:
            try:
                post_handler(message, result)
            except Exception as e:
                logger.error(f"Post-handler error: {e}")
        
        return result
    
    def handle_request(
        self,
        signature: str,
        timestamp: str,
        nonce: str,
        encrypt_text: Optional[str] = None,
        plaintext_xml: Optional[str] = None,
        validate_time: bool = True
    ) -> Any:
        if encrypt_text:
            xml_content = self.verify_and_decrypt(
                signature,
                timestamp,
                nonce,
                encrypt_text,
                validate_time=validate_time
            )
        elif plaintext_xml:
            verify_request(
                self.token,
                timestamp,
                nonce,
                signature,
                validate_time=validate_time
            )
            xml_content = plaintext_xml
        else:
            raise ValueError("Either encrypt_text or plaintext_xml must be provided")
        
        message = parse_xml_message(xml_content, self.message_registry)
        
        return self.dispatch(message)

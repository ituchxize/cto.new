import os
from typing import Optional
from dotenv import load_dotenv
from .exceptions import ConfigurationError
from .logging_config import get_logger

logger = get_logger(__name__)


class WeComConfig:
    def __init__(
        self,
        corp_id: Optional[str] = None,
        token: Optional[str] = None,
        aes_key: Optional[str] = None,
        agent_id: Optional[str] = None,
        load_from_env: bool = True
    ):
        if load_from_env:
            load_dotenv()
        
        self.corp_id = corp_id or os.getenv("WECOM_CORP_ID")
        self.token = token or os.getenv("WECOM_TOKEN")
        self.aes_key = aes_key or os.getenv("WECOM_AES_KEY")
        self.agent_id = agent_id or os.getenv("WECOM_AGENT_ID")
        
        self._validate()
        logger.info("WeComConfig loaded successfully")
    
    def _validate(self):
        required_fields = {
            "corp_id": self.corp_id,
            "token": self.token,
            "aes_key": self.aes_key,
        }
        
        missing = [field for field, value in required_fields.items() if not value]
        
        if missing:
            error_msg = f"Missing required configuration fields: {', '.join(missing)}"
            logger.error(error_msg)
            raise ConfigurationError(error_msg)
        
        if len(self.aes_key) != 43:
            error_msg = f"Invalid AES key length: expected 43 characters, got {len(self.aes_key)}"
            logger.error(error_msg)
            raise ConfigurationError(error_msg)
    
    def __repr__(self):
        return (
            f"WeComConfig(corp_id={self.corp_id!r}, "
            f"token=*****, aes_key=*****, agent_id={self.agent_id!r})"
        )

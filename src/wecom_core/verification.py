import hashlib
from typing import Optional
from .exceptions import VerificationError
from .logging_config import get_logger

logger = get_logger(__name__)


def verify_signature(
    token: str,
    timestamp: str,
    nonce: str,
    signature: str,
    encrypt: Optional[str] = None
) -> bool:
    try:
        if encrypt:
            elements = [token, timestamp, nonce, encrypt]
        else:
            elements = [token, timestamp, nonce]
        
        elements.sort()
        content = "".join(elements)
        
        computed_signature = hashlib.sha1(content.encode("utf-8")).hexdigest()
        
        is_valid = computed_signature == signature
        
        if is_valid:
            logger.debug(f"Signature verification successful")
        else:
            logger.warning(
                f"Signature verification failed: "
                f"expected={signature}, computed={computed_signature}"
            )
        
        return is_valid
    
    except Exception as e:
        logger.error(f"Error during signature verification: {e}")
        raise VerificationError(f"Signature verification error: {e}") from e


def validate_timestamp(timestamp: str, max_age_seconds: int = 300) -> bool:
    try:
        import time
        timestamp_int = int(timestamp)
        current_time = int(time.time())
        age = abs(current_time - timestamp_int)
        
        if age > max_age_seconds:
            logger.warning(
                f"Timestamp validation failed: age={age}s exceeds max_age={max_age_seconds}s"
            )
            return False
        
        logger.debug(f"Timestamp validation successful: age={age}s")
        return True
    
    except ValueError as e:
        logger.error(f"Invalid timestamp format: {timestamp}")
        raise VerificationError(f"Invalid timestamp format: {e}") from e


def verify_request(
    token: str,
    timestamp: str,
    nonce: str,
    signature: str,
    encrypt: Optional[str] = None,
    validate_time: bool = True,
    max_age_seconds: int = 300
) -> bool:
    if validate_time and not validate_timestamp(timestamp, max_age_seconds):
        raise VerificationError("Timestamp validation failed")
    
    if not verify_signature(token, timestamp, nonce, signature, encrypt):
        raise VerificationError("Signature verification failed")
    
    logger.info("Request verification successful")
    return True

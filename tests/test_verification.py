import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from wecom_core import verify_signature, validate_timestamp, verify_request
from wecom_core.exceptions import VerificationError


def test_verify_signature_valid():
    token = "QDG6eK"
    timestamp = "1409659813"
    nonce = "1372623149"
    
    import hashlib
    elements = [token, timestamp, nonce]
    elements.sort()
    signature = hashlib.sha1("".join(elements).encode("utf-8")).hexdigest()
    
    assert verify_signature(token, timestamp, nonce, signature) is True


def test_verify_signature_invalid():
    token = "QDG6eK"
    timestamp = "1409659813"
    nonce = "1372623149"
    signature = "invalid_signature"
    
    assert verify_signature(token, timestamp, nonce, signature) is False


def test_verify_signature_with_encrypt():
    token = "test_token"
    timestamp = "1234567890"
    nonce = "test_nonce"
    encrypt = "encrypted_data"
    
    import hashlib
    elements = [token, timestamp, nonce, encrypt]
    elements.sort()
    expected_sig = hashlib.sha1("".join(elements).encode()).hexdigest()
    
    assert verify_signature(token, timestamp, nonce, expected_sig, encrypt) is True


def test_validate_timestamp_valid():
    import time
    current_timestamp = str(int(time.time()))
    
    assert validate_timestamp(current_timestamp, max_age_seconds=300) is True


def test_validate_timestamp_expired():
    old_timestamp = "1000000000"
    
    assert validate_timestamp(old_timestamp, max_age_seconds=300) is False


def test_verify_request_success():
    import time
    token = "test_token"
    timestamp = str(int(time.time()))
    nonce = "test_nonce"
    
    import hashlib
    elements = [token, timestamp, nonce]
    elements.sort()
    signature = hashlib.sha1("".join(elements).encode()).hexdigest()
    
    assert verify_request(token, timestamp, nonce, signature, validate_time=True) is True


def test_verify_request_invalid_signature():
    import time
    token = "test_token"
    timestamp = str(int(time.time()))
    nonce = "test_nonce"
    signature = "invalid_signature"
    
    with pytest.raises(VerificationError):
        verify_request(token, timestamp, nonce, signature, validate_time=False)

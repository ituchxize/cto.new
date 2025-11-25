import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from wecom_core import WXBizMsgCrypt
from wecom_core.exceptions import DecryptionError


def test_encryption_decryption_roundtrip():
    token = "QDG6eK"
    encoding_aes_key = "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
    corp_id = "wx5823bf96d3bd56c7"
    
    crypto = WXBizMsgCrypt(token, encoding_aes_key, corp_id)
    
    plaintext = "Hello, WeChat Enterprise!"
    nonce = "test_nonce_12345"
    
    encrypted = crypto.encrypt(plaintext, nonce)
    assert encrypted is not None
    assert len(encrypted) > 0
    
    decrypted, from_corp = crypto.decrypt(encrypted)
    assert decrypted == plaintext
    assert from_corp == corp_id


def test_encryption_with_xml():
    token = "QDG6eK"
    encoding_aes_key = "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
    corp_id = "wx5823bf96d3bd56c7"
    
    crypto = WXBizMsgCrypt(token, encoding_aes_key, corp_id)
    
    xml_message = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[test_user]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[text]]></MsgType>
        <Content><![CDATA[Test message]]></Content>
    </xml>"""
    
    encrypted = crypto.encrypt(xml_message)
    decrypted, from_corp = crypto.decrypt(encrypted)
    
    assert from_corp == corp_id
    assert "test_user" in decrypted
    assert "Test message" in decrypted


def test_invalid_aes_key_length():
    token = "test"
    invalid_key = "short_key"
    corp_id = "test_corp"
    
    with pytest.raises(ValueError):
        WXBizMsgCrypt(token, invalid_key, corp_id)


def test_decrypt_with_wrong_corp_id():
    token = "QDG6eK"
    encoding_aes_key = "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
    corp_id = "wx5823bf96d3bd56c7"
    wrong_corp_id = "wrong_corp_id"
    
    crypto1 = WXBizMsgCrypt(token, encoding_aes_key, corp_id)
    crypto2 = WXBizMsgCrypt(token, encoding_aes_key, wrong_corp_id)
    
    plaintext = "Test message"
    encrypted = crypto1.encrypt(plaintext)
    
    with pytest.raises(DecryptionError):
        crypto2.decrypt(encrypted)

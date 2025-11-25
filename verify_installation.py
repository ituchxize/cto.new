#!/usr/bin/env python3
"""
Verification script to ensure the WeCom Core package is correctly installed
and all components are working properly.
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))


def check_imports():
    """Verify all imports work correctly"""
    print("Checking imports...", end=" ")
    try:
        import wecom_core
        from wecom_core import (
            WeComConfig,
            MessageDispatcher,
            WXBizMsgCrypt,
            verify_signature,
            parse_xml_message,
            TextMessage,
            EventMessage,
        )
        print("✓")
        return True
    except Exception as e:
        print(f"✗ {e}")
        return False


def check_version():
    """Verify version information"""
    print("Checking version...", end=" ")
    try:
        import wecom_core
        version = wecom_core.__version__
        if version:
            print(f"✓ (v{version})")
            return True
        else:
            print("✗ No version found")
            return False
    except Exception as e:
        print(f"✗ {e}")
        return False


def check_exports():
    """Verify __all__ exports"""
    print("Checking exports...", end=" ")
    try:
        import wecom_core
        exports = wecom_core.__all__
        if len(exports) > 0:
            print(f"✓ ({len(exports)} items)")
            return True
        else:
            print("✗ No exports found")
            return False
    except Exception as e:
        print(f"✗ {e}")
        return False


def check_config():
    """Verify configuration can be created"""
    print("Checking configuration...", end=" ")
    try:
        from wecom_core import WeComConfig
        config = WeComConfig(
            corp_id="test_corp",
            token="test_token",
            aes_key="jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C",
            load_from_env=False
        )
        print("✓")
        return True
    except Exception as e:
        print(f"✗ {e}")
        return False


def check_verification():
    """Verify signature verification works"""
    print("Checking verification...", end=" ")
    try:
        from wecom_core import verify_signature
        import hashlib
        
        token = "test"
        timestamp = "123456"
        nonce = "abc"
        elements = [token, timestamp, nonce]
        elements.sort()
        sig = hashlib.sha1("".join(elements).encode()).hexdigest()
        
        result = verify_signature(token, timestamp, nonce, sig)
        if result:
            print("✓")
            return True
        else:
            print("✗ Verification returned False")
            return False
    except Exception as e:
        print(f"✗ {e}")
        return False


def check_crypto():
    """Verify encryption/decryption works"""
    print("Checking crypto...", end=" ")
    try:
        from wecom_core import WXBizMsgCrypt
        
        crypto = WXBizMsgCrypt(
            "test",
            "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C",
            "test_corp"
        )
        
        plaintext = "Hello, World!"
        encrypted = crypto.encrypt(plaintext, "1234567890123456")
        decrypted, corp = crypto.decrypt(encrypted)
        
        if decrypted == plaintext and corp == "test_corp":
            print("✓")
            return True
        else:
            print("✗ Round-trip failed")
            return False
    except Exception as e:
        print(f"✗ {e}")
        return False


def check_models():
    """Verify message parsing works"""
    print("Checking models...", end=" ")
    try:
        from wecom_core import parse_xml_message, TextMessage
        
        xml = """<xml>
            <ToUserName><![CDATA[test_corp]]></ToUserName>
            <FromUserName><![CDATA[user123]]></FromUserName>
            <CreateTime>1234567890</CreateTime>
            <MsgType><![CDATA[text]]></MsgType>
            <Content><![CDATA[Test message]]></Content>
            <MsgId>123456</MsgId>
        </xml>"""
        
        message = parse_xml_message(xml)
        
        if isinstance(message, TextMessage) and message.content == "Test message":
            print("✓")
            return True
        else:
            print("✗ Parse result incorrect")
            return False
    except Exception as e:
        print(f"✗ {e}")
        return False


def check_dispatcher():
    """Verify dispatcher works"""
    print("Checking dispatcher...", end=" ")
    try:
        from wecom_core import MessageDispatcher, parse_xml_message
        
        dispatcher = MessageDispatcher(
            "test",
            "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C",
            "test_corp"
        )
        
        handler_called = []
        
        @dispatcher.message_handler("text")
        def handle(message):
            handler_called.append(True)
            return "handled"
        
        xml = """<xml>
            <ToUserName><![CDATA[test_corp]]></ToUserName>
            <FromUserName><![CDATA[user123]]></FromUserName>
            <CreateTime>1234567890</CreateTime>
            <MsgType><![CDATA[text]]></MsgType>
            <Content><![CDATA[Test]]></Content>
            <MsgId>123456</MsgId>
        </xml>"""
        
        message = parse_xml_message(xml)
        result = dispatcher.dispatch(message)
        
        if result == "handled" and handler_called:
            print("✓")
            return True
        else:
            print("✗ Dispatch failed")
            return False
    except Exception as e:
        print(f"✗ {e}")
        return False


def main():
    print("=" * 60)
    print("WeCom Core Package Verification")
    print("=" * 60)
    print()
    
    checks = [
        check_imports,
        check_version,
        check_exports,
        check_config,
        check_verification,
        check_crypto,
        check_models,
        check_dispatcher,
    ]
    
    results = [check() for check in checks]
    
    print()
    print("=" * 60)
    
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"✓ All checks passed ({passed}/{total})")
        print("=" * 60)
        print()
        print("The WeCom Core package is correctly installed and working!")
        return 0
    else:
        print(f"✗ Some checks failed ({passed}/{total} passed)")
        print("=" * 60)
        print()
        print("Please check the errors above and ensure:")
        print("1. Dependencies are installed: pip install -r requirements.txt")
        print("2. Package is installed: pip install -e .")
        return 1


if __name__ == "__main__":
    sys.exit(main())

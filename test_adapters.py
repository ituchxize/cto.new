#!/usr/bin/env python3
"""
Simple test to verify that all adapters can be imported successfully.
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

def test_imports():
    print("Testing adapter imports...")
    
    try:
        from wecom_core.adapters import WeComCallbackHandler
        print("✓ WeComCallbackHandler imported")
    except ImportError as e:
        print(f"✗ Failed to import WeComCallbackHandler: {e}")
        return False
    
    try:
        from wecom_core.adapters.flask_adapter import create_wecom_blueprint, create_wecom_view
        print("✓ Flask adapter imported")
    except ImportError as e:
        print(f"✗ Failed to import Flask adapter: {e}")
        print("  (This is expected if Flask is not installed)")
    
    try:
        from wecom_core.adapters.django_adapter import wecom_callback_view, setup_wecom_callback, create_wecom_view
        print("✓ Django adapter imported")
    except ImportError as e:
        print(f"✗ Failed to import Django adapter: {e}")
        print("  (This is expected if Django is not installed)")
    
    try:
        from wecom_core.adapters.fastapi_adapter import create_wecom_router
        print("✓ FastAPI adapter imported")
    except ImportError as e:
        print(f"✗ Failed to import FastAPI adapter: {e}")
        print("  (This is expected if FastAPI is not installed)")
    
    return True


def test_handler_creation():
    print("\nTesting handler creation...")
    
    try:
        from wecom_core.adapters import WeComCallbackHandler
        
        token = "QDG6eK"
        encoding_aes_key = "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
        corp_id = "wx5823bf96d3bd56c7"
        
        handler = WeComCallbackHandler(token, encoding_aes_key, corp_id)
        print("✓ Handler created successfully")
        print(f"  Token: {handler.token}")
        print(f"  Corp ID: {handler.corp_id}")
        return True
    except Exception as e:
        print(f"✗ Failed to create handler: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("="*60)
    print("Adapter Integration Test")
    print("="*60)
    
    success = True
    success = test_imports() and success
    success = test_handler_creation() and success
    
    print("\n" + "="*60)
    if success:
        print("All tests passed!")
    else:
        print("Some tests failed!")
    print("="*60)
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())

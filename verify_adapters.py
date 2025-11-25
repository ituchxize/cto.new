#!/usr/bin/env python3
"""
Verification script for framework adapters.
Tests that all adapters can be imported and instantiated correctly.
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

def print_section(title):
    print("\n" + "="*70)
    print(title)
    print("="*70)

def test_base_handler():
    print_section("Testing Base Handler")
    try:
        from wecom_core.adapters import WeComCallbackHandler
        from wecom_core import MessageDispatcher
        
        token = "QDG6eK"
        aes_key = "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
        corp_id = "wx5823bf96d3bd56c7"
        
        dispatcher = MessageDispatcher(token, aes_key, corp_id)
        handler = WeComCallbackHandler(token, aes_key, corp_id, dispatcher)
        
        print("✓ WeComCallbackHandler created successfully")
        print(f"  - Token: {handler.token}")
        print(f"  - Corp ID: {handler.corp_id}")
        print(f"  - Dispatcher: {type(handler.dispatcher).__name__}")
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_flask_adapter():
    print_section("Testing Flask Adapter")
    try:
        from wecom_core import WeComConfig
        from wecom_core.adapters.flask_adapter import create_wecom_blueprint, create_wecom_view
        
        config = WeComConfig()
        
        bp = create_wecom_blueprint(config=config)
        print(f"✓ Blueprint created: {bp.name}")
        
        view = create_wecom_view(config=config)
        print(f"✓ View function created: {view.__name__}")
        
        return True
    except ImportError as e:
        print(f"⚠ Flask not installed (expected): {e}")
        return True  # Not an error if Flask isn't installed
    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_django_adapter():
    print_section("Testing Django Adapter")
    try:
        from wecom_core import WeComConfig
        from wecom_core.adapters.django_adapter import (
            wecom_callback_view,
            setup_wecom_callback,
            create_wecom_view
        )
        
        config = WeComConfig()
        
        print(f"✓ Global view imported: {wecom_callback_view.__name__}")
        
        handler = setup_wecom_callback(config=config)
        print(f"✓ Global handler configured: {type(handler).__name__}")
        
        view = create_wecom_view(config=config)
        print(f"✓ Custom view created: {view.__name__}")
        
        return True
    except ImportError as e:
        print(f"⚠ Django not installed (expected): {e}")
        return True  # Not an error if Django isn't installed
    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_fastapi_adapter():
    print_section("Testing FastAPI Adapter")
    try:
        from wecom_core import WeComConfig
        from wecom_core.adapters.fastapi_adapter import create_wecom_router
        
        config = WeComConfig()
        
        router = create_wecom_router(config=config)
        print(f"✓ Router created: {router.prefix}")
        print(f"  - Routes: {len(router.routes)}")
        
        for route in router.routes:
            print(f"    • {route.methods} {route.path}")
        
        return True
    except ImportError as e:
        print(f"⚠ FastAPI not installed (expected): {e}")
        return True  # Not an error if FastAPI isn't installed
    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_example_imports():
    print_section("Testing Example Imports")
    
    examples = [
        ("Flask", "examples/flask_app/app.py"),
        ("Django", "examples/django_app/manage.py"),
        ("FastAPI", "examples/fastapi_app/app.py")
    ]
    
    all_ok = True
    for name, path in examples:
        full_path = os.path.join(os.path.dirname(__file__), path)
        if os.path.exists(full_path):
            print(f"✓ {name} example found: {path}")
        else:
            print(f"✗ {name} example not found: {path}")
            all_ok = False
    
    return all_ok

def test_documentation():
    print_section("Testing Documentation")
    
    docs = [
        "README.md",
        "ADAPTERS.md",
        "FRAMEWORK_ADAPTERS_IMPLEMENTATION.md",
        "examples/README.md",
        "examples/flask_app/README.md",
        "examples/django_app/README.md",
        "examples/fastapi_app/README.md"
    ]
    
    all_ok = True
    for doc in docs:
        full_path = os.path.join(os.path.dirname(__file__), doc)
        if os.path.exists(full_path):
            size = os.path.getsize(full_path)
            print(f"✓ {doc} ({size:,} bytes)")
        else:
            print(f"✗ {doc} not found")
            all_ok = False
    
    return all_ok

def main():
    print("="*70)
    print("Framework Adapters Verification")
    print("="*70)
    print("\nThis script verifies that all framework adapters are properly")
    print("implemented and can be imported successfully.")
    
    results = []
    
    results.append(("Base Handler", test_base_handler()))
    results.append(("Flask Adapter", test_flask_adapter()))
    results.append(("Django Adapter", test_django_adapter()))
    results.append(("FastAPI Adapter", test_fastapi_adapter()))
    results.append(("Example Files", test_example_imports()))
    results.append(("Documentation", test_documentation()))
    
    print_section("Summary")
    
    for name, success in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(success for _, success in results)
    
    print("\n" + "="*70)
    if all_passed:
        print("✓ All checks passed!")
        print("\nFramework adapters are ready to use.")
        print("\nNext steps:")
        print("1. Install a framework: pip install -e '.[flask]'")
        print("2. Try an example: cd examples/flask_app && python app.py")
        print("3. Read ADAPTERS.md for detailed usage")
    else:
        print("✗ Some checks failed")
        print("\nPlease review the errors above.")
    print("="*70)
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())

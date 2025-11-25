#!/usr/bin/env python3
import sys
import os
import hashlib
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../src"))

from wecom_core import WXBizMsgCrypt


def generate_test_data():
    token = "QDG6eK"
    encoding_aes_key = "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
    corp_id = "wx5823bf96d3bd56c7"
    
    crypto = WXBizMsgCrypt(token, encoding_aes_key, corp_id)
    
    plaintext_xml = """<xml>
    <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
    <FromUserName><![CDATA[TestUser]]></FromUserName>
    <CreateTime>{}</CreateTime>
    <MsgType><![CDATA[text]]></MsgType>
    <Content><![CDATA[Hello from test!]]></Content>
    <MsgId>1234567890</MsgId>
    <AgentID>1</AgentID>
</xml>""".format(int(time.time()))
    
    timestamp = str(int(time.time()))
    nonce = "test_nonce_12345"
    
    encrypted = crypto.encrypt(plaintext_xml)
    
    elements = sorted([token, timestamp, nonce, encrypted])
    signature = hashlib.sha1("".join(elements).encode()).hexdigest()
    
    return {
        "token": token,
        "encoding_aes_key": encoding_aes_key,
        "corp_id": corp_id,
        "timestamp": timestamp,
        "nonce": nonce,
        "encrypted": encrypted,
        "signature": signature,
        "plaintext": plaintext_xml
    }


def generate_verification_data():
    token = "QDG6eK"
    encoding_aes_key = "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
    corp_id = "wx5823bf96d3bd56c7"
    
    crypto = WXBizMsgCrypt(token, encoding_aes_key, corp_id)
    
    timestamp = str(int(time.time()))
    nonce = "verify_nonce_678"
    echostr_plain = "test_echo_string"
    
    echostr_encrypted = crypto.encrypt(echostr_plain)
    
    elements = sorted([token, timestamp, nonce, echostr_encrypted])
    signature = hashlib.sha1("".join(elements).encode()).hexdigest()
    
    return {
        "timestamp": timestamp,
        "nonce": nonce,
        "echostr": echostr_encrypted,
        "signature": signature,
        "expected_response": echostr_plain
    }


def print_curl_commands(base_url="http://localhost:5000"):
    print("\n" + "="*70)
    print("TEST COMMANDS")
    print("="*70)
    
    print("\n1. Verification (GET) Test:")
    print("-" * 70)
    verify_data = generate_verification_data()
    print(f"\nExpected response: {verify_data['expected_response']}")
    print(f"\ncurl command:")
    print(f'curl "{base_url}/wechat/callback?'
          f'msg_signature={verify_data["signature"]}&'
          f'timestamp={verify_data["timestamp"]}&'
          f'nonce={verify_data["nonce"]}&'
          f'echostr={verify_data["echostr"]}"')
    
    print("\n" + "="*70)
    print("\n2. Message (POST) Test:")
    print("-" * 70)
    msg_data = generate_test_data()
    post_body = f'<xml><Encrypt><![CDATA[{msg_data["encrypted"]}]]></Encrypt></xml>'
    
    print(f"\nEncrypted message body:")
    print(post_body[:100] + "...")
    print(f"\ncurl command:")
    print(f'curl -X POST "{base_url}/wechat/callback?'
          f'msg_signature={msg_data["signature"]}&'
          f'timestamp={msg_data["timestamp"]}&'
          f'nonce={msg_data["nonce"]}" \\')
    print(f'  -H "Content-Type: application/xml" \\')
    print(f'  -d \'{post_body}\'')
    
    print("\n" + "="*70)


def generate_python_test_script():
    print("\n" + "="*70)
    print("PYTHON TEST SCRIPT")
    print("="*70)
    
    verify_data = generate_verification_data()
    msg_data = generate_test_data()
    post_body = f'<xml><Encrypt><![CDATA[{msg_data["encrypted"]}]]></Encrypt></xml>'
    
    print('''#!/usr/bin/env python3
import requests

BASE_URL = "http://localhost:5000"  # Change port as needed

# Test 1: Verification (GET)
print("Testing verification endpoint...")
verify_url = (
    f"{BASE_URL}/wechat/callback?"
    f"msg_signature=''' + verify_data["signature"] + '''&"
    f"timestamp=''' + verify_data["timestamp"] + '''&"
    f"nonce=''' + verify_data["nonce"] + '''&"
    f"echostr=''' + verify_data["echostr"] + '''"
)

response = requests.get(verify_url)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
expected = "''' + verify_data["expected_response"] + '''"
print(f"Expected: {expected}")
print(f"Match: {response.text == expected}")

# Test 2: Message (POST)
print("\\nTesting message endpoint...")
msg_url = (
    f"{BASE_URL}/wechat/callback?"
    f"msg_signature=''' + msg_data["signature"] + '''&"
    f"timestamp=''' + msg_data["timestamp"] + '''&"
    f"nonce=''' + msg_data["nonce"] + '''"
)

post_data = """''' + post_body + '''"""

response = requests.post(
    msg_url,
    data=post_data,
    headers={"Content-Type": "application/xml"}
)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
''')
    
    print("="*70)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate test data for WeChat callback endpoints")
    parser.add_argument(
        "--framework",
        choices=["flask", "django", "fastapi"],
        default="flask",
        help="Framework to generate tests for"
    )
    
    args = parser.parse_args()
    
    port_map = {
        "flask": 5000,
        "django": 8000,
        "fastapi": 8000
    }
    
    base_url = f"http://localhost:{port_map[args.framework]}"
    
    print("="*70)
    print(f"WeChat Callback Test Data Generator - {args.framework.upper()}")
    print("="*70)
    
    print(f"\nBase URL: {base_url}")
    print(f"Endpoint: {base_url}/wechat/callback")
    
    print_curl_commands(base_url)
    generate_python_test_script()
    
    print("\n" + "="*70)
    print("CONFIGURATION")
    print("="*70)
    print("\nMake sure your .env file contains:")
    print("WECOM_CORP_ID=wx5823bf96d3bd56c7")
    print("WECOM_TOKEN=QDG6eK")
    print("WECOM_AES_KEY=jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C")
    print("WECOM_AGENT_ID=1")
    print("="*70)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from wecom_core import (
    setup_logging,
    get_logger,
    verify_signature,
    verify_request,
    WXBizMsgCrypt,
    parse_xml_message,
    MessageDispatcher,
    TextMessage,
    EventMessage,
)

setup_logging()
logger = get_logger(__name__)


def demo_signature_verification():
    print("\n" + "="*60)
    print("DEMO 1: Signature Verification")
    print("="*60)
    
    token = "QDG6eK"
    timestamp = "1409659813"
    nonce = "1372623149"
    signature = "dd6b9c95b495b3f7e2901bfbc76c664930ffdb96"
    
    try:
        is_valid = verify_signature(token, timestamp, nonce, signature)
        print(f"✓ Signature verification result: {is_valid}")
    except Exception as e:
        print(f"✗ Signature verification failed: {e}")
    
    print("\nTesting with wrong signature:")
    try:
        is_valid = verify_signature(token, timestamp, nonce, "wrong_signature")
        print(f"  Result: {is_valid}")
    except Exception as e:
        print(f"  Expected failure: {e}")


def demo_encryption_decryption():
    print("\n" + "="*60)
    print("DEMO 2: Encryption & Decryption")
    print("="*60)
    
    token = "QDG6eK"
    encoding_aes_key = "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
    corp_id = "wx5823bf96d3bd56c7"
    
    crypto = WXBizMsgCrypt(token, encoding_aes_key, corp_id)
    
    plaintext = "<xml><ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName><FromUserName><![CDATA[mycreate]]></FromUserName><CreateTime>1409659813</CreateTime><MsgType><![CDATA[text]]></MsgType><Content><![CDATA[hello]]></Content><MsgId>4561255354251345929</MsgId><AgentID>1</AgentID></xml>"
    
    try:
        encrypted = crypto.encrypt(plaintext, nonce="1234567890123456")
        print(f"✓ Encrypted message (first 50 chars): {encrypted[:50]}...")
        
        decrypted, from_corp = crypto.decrypt(encrypted)
        print(f"✓ Decrypted successfully from corp: {from_corp}")
        print(f"  Message preview (first 100 chars): {decrypted[:100]}...")
        
        if plaintext == decrypted:
            print("✓ Encryption/Decryption round-trip successful!")
        else:
            print("✗ Round-trip failed - messages don't match")
    
    except Exception as e:
        print(f"✗ Encryption/Decryption failed: {e}")
    
    print("\nTesting decryption with known encrypted message:")
    known_encrypted = "jK7v/inCGDuTvZDL6k8OzX3cXFiIjdwZ8UzqLqEXsIxoD5WYLYELXHLzD7QZKxPxJPPSmV4DyLxZdJhPWUe4hDCJ9O3RZWB6xq2VTHTvZD5KxPxJPPSmV4="
    try:
        decrypted, from_corp = crypto.decrypt(known_encrypted)
        print(f"✓ Decrypted from corp: {from_corp}")
        print(f"  Content preview: {decrypted[:100]}...")
    except Exception as e:
        print(f"  Expected failure (invalid test data): {e}")


def demo_message_parsing():
    print("\n" + "="*60)
    print("DEMO 3: Message Parsing")
    print("="*60)
    
    text_xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[UserID123]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[text]]></MsgType>
        <Content><![CDATA[Hello, Enterprise WeChat!]]></Content>
        <MsgId>4561255354251345929</MsgId>
        <AgentID>1</AgentID>
    </xml>"""
    
    try:
        message = parse_xml_message(text_xml)
        print(f"✓ Parsed message type: {type(message).__name__}")
        print(f"  From: {message.from_user_name}")
        print(f"  To: {message.to_user_name}")
        print(f"  Type: {message.msg_type}")
        if isinstance(message, TextMessage):
            print(f"  Content: {message.content}")
    except Exception as e:
        print(f"✗ Message parsing failed: {e}")
    
    event_xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[UserID456]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[event]]></MsgType>
        <Event><![CDATA[subscribe]]></Event>
        <AgentID>1</AgentID>
    </xml>"""
    
    try:
        message = parse_xml_message(event_xml)
        print(f"\n✓ Parsed event type: {type(message).__name__}")
        print(f"  Event: {message.event}")
    except Exception as e:
        print(f"✗ Event parsing failed: {e}")
    
    image_xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[UserID789]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[image]]></MsgType>
        <PicUrl><![CDATA[http://example.com/image.jpg]]></PicUrl>
        <MediaId><![CDATA[media_id_12345]]></MediaId>
        <MsgId>4561255354251345930</MsgId>
        <AgentID>1</AgentID>
    </xml>"""
    
    try:
        message = parse_xml_message(image_xml)
        print(f"\n✓ Parsed image message")
        print(f"  PicUrl: {message.pic_url}")
        print(f"  MediaId: {message.media_id}")
    except Exception as e:
        print(f"✗ Image parsing failed: {e}")


def demo_dispatcher():
    print("\n" + "="*60)
    print("DEMO 4: Message Dispatcher")
    print("="*60)
    
    token = "QDG6eK"
    encoding_aes_key = "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
    corp_id = "wx5823bf96d3bd56c7"
    
    dispatcher = MessageDispatcher(token, encoding_aes_key, corp_id)
    
    @dispatcher.message_handler("text")
    def handle_text(message: TextMessage):
        print(f"  → Text handler called: {message.content}")
        return f"Received: {message.content}"
    
    @dispatcher.event_handler("subscribe")
    def handle_subscribe(message: EventMessage):
        print(f"  → Subscribe handler called from: {message.from_user_name}")
        return "Welcome!"
    
    @dispatcher.default_handler()
    def handle_default(message):
        print(f"  → Default handler called for: {message.msg_type}")
        return "Message received"
    
    dispatcher.add_pre_handler(lambda msg: print(f"  [Pre-hook] Processing {msg.msg_type}"))
    dispatcher.add_post_handler(lambda msg, result: print(f"  [Post-hook] Result: {result}"))
    
    text_xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[UserID123]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[text]]></MsgType>
        <Content><![CDATA[Hello dispatcher!]]></Content>
        <MsgId>4561255354251345929</MsgId>
        <AgentID>1</AgentID>
    </xml>"""
    
    print("\nDispatching text message:")
    try:
        message = parse_xml_message(text_xml)
        result = dispatcher.dispatch(message)
        print(f"✓ Dispatch completed with result: {result}")
    except Exception as e:
        print(f"✗ Dispatch failed: {e}")
    
    event_xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[UserID456]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[event]]></MsgType>
        <Event><![CDATA[subscribe]]></Event>
        <AgentID>1</AgentID>
    </xml>"""
    
    print("\nDispatching event message:")
    try:
        message = parse_xml_message(event_xml)
        result = dispatcher.dispatch(message)
        print(f"✓ Dispatch completed with result: {result}")
    except Exception as e:
        print(f"✗ Dispatch failed: {e}")


def demo_full_workflow():
    print("\n" + "="*60)
    print("DEMO 5: Full Workflow (Verify + Decrypt + Parse + Dispatch)")
    print("="*60)
    
    token = "QDG6eK"
    encoding_aes_key = "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
    corp_id = "wx5823bf96d3bd56c7"
    
    dispatcher = MessageDispatcher(token, encoding_aes_key, corp_id)
    
    @dispatcher.message_handler("text")
    def handle_text(message: TextMessage):
        return f"Echo: {message.content}"
    
    plaintext_xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[UserTest]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[text]]></MsgType>
        <Content><![CDATA[Full workflow test]]></Content>
        <MsgId>4561255354251345929</MsgId>
        <AgentID>1</AgentID>
    </xml>"""
    
    print("\nSimulating incoming request (plaintext mode):")
    timestamp = "1409659813"
    nonce = "1372623149"
    
    elements = [token, timestamp, nonce]
    elements.sort()
    import hashlib
    signature = hashlib.sha1("".join(elements).encode()).hexdigest()
    
    print(f"  Timestamp: {timestamp}")
    print(f"  Nonce: {nonce}")
    print(f"  Signature: {signature}")
    
    try:
        result = dispatcher.handle_request(
            signature=signature,
            timestamp=timestamp,
            nonce=nonce,
            plaintext_xml=plaintext_xml,
            validate_time=False
        )
        print(f"✓ Full workflow completed successfully!")
        print(f"  Result: {result}")
    except Exception as e:
        print(f"✗ Workflow failed: {e}")
        import traceback
        traceback.print_exc()


def main():
    print("\n" + "="*60)
    print("Enterprise WeChat Message Handler - Unit Demo")
    print("="*60)
    
    demo_signature_verification()
    demo_encryption_decryption()
    demo_message_parsing()
    demo_dispatcher()
    demo_full_workflow()
    
    print("\n" + "="*60)
    print("All demos completed!")
    print("="*60)
    print("\nThe wecom_core module is ready to be imported by framework adapters.")
    print("Example usage:")
    print("  from wecom_core import WeComConfig, MessageDispatcher")
    print("  config = WeComConfig()")
    print("  dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)")


if __name__ == "__main__":
    main()

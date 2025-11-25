import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from wecom_core import MessageDispatcher, TextMessage, EventMessage, parse_xml_message


def test_dispatcher_text_handler():
    token = "QDG6eK"
    encoding_aes_key = "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
    corp_id = "wx5823bf96d3bd56c7"
    
    dispatcher = MessageDispatcher(token, encoding_aes_key, corp_id)
    
    handler_called = []
    
    @dispatcher.message_handler("text")
    def handle_text(message: TextMessage):
        handler_called.append(message.content)
        return "handled"
    
    xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[user123]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[text]]></MsgType>
        <Content><![CDATA[Test content]]></Content>
        <MsgId>123456</MsgId>
        <AgentID>1</AgentID>
    </xml>"""
    
    message = parse_xml_message(xml)
    result = dispatcher.dispatch(message)
    
    assert result == "handled"
    assert "Test content" in handler_called


def test_dispatcher_event_handler():
    token = "QDG6eK"
    encoding_aes_key = "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
    corp_id = "wx5823bf96d3bd56c7"
    
    dispatcher = MessageDispatcher(token, encoding_aes_key, corp_id)
    
    event_handled = []
    
    @dispatcher.event_handler("subscribe")
    def handle_subscribe(message: EventMessage):
        event_handled.append(message.event)
        return "subscribed"
    
    xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[user456]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[event]]></MsgType>
        <Event><![CDATA[subscribe]]></Event>
        <AgentID>1</AgentID>
    </xml>"""
    
    message = parse_xml_message(xml)
    result = dispatcher.dispatch(message)
    
    assert result == "subscribed"
    assert "subscribe" in event_handled


def test_dispatcher_default_handler():
    token = "QDG6eK"
    encoding_aes_key = "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
    corp_id = "wx5823bf96d3bd56c7"
    
    dispatcher = MessageDispatcher(token, encoding_aes_key, corp_id)
    
    default_called = []
    
    @dispatcher.default_handler()
    def handle_default(message):
        default_called.append(message.msg_type)
        return "default"
    
    xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[user789]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[voice]]></MsgType>
        <MediaId><![CDATA[media123]]></MediaId>
        <MsgId>123456</MsgId>
        <AgentID>1</AgentID>
    </xml>"""
    
    message = parse_xml_message(xml)
    result = dispatcher.dispatch(message)
    
    assert result == "default"
    assert "voice" in default_called


def test_dispatcher_hooks():
    token = "QDG6eK"
    encoding_aes_key = "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
    corp_id = "wx5823bf96d3bd56c7"
    
    dispatcher = MessageDispatcher(token, encoding_aes_key, corp_id)
    
    hook_calls = []
    
    dispatcher.add_pre_handler(lambda msg: hook_calls.append("pre"))
    dispatcher.add_post_handler(lambda msg, result: hook_calls.append("post"))
    
    @dispatcher.message_handler("text")
    def handle_text(message):
        hook_calls.append("handler")
        return "done"
    
    xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[user999]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[text]]></MsgType>
        <Content><![CDATA[Hook test]]></Content>
        <MsgId>123456</MsgId>
        <AgentID>1</AgentID>
    </xml>"""
    
    message = parse_xml_message(xml)
    dispatcher.dispatch(message)
    
    assert hook_calls == ["pre", "handler", "post"]


def test_dispatcher_plaintext_request():
    token = "QDG6eK"
    encoding_aes_key = "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
    corp_id = "wx5823bf96d3bd56c7"
    
    dispatcher = MessageDispatcher(token, encoding_aes_key, corp_id)
    
    @dispatcher.message_handler("text")
    def handle_text(message: TextMessage):
        return f"Echo: {message.content}"
    
    xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[user_plain]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[text]]></MsgType>
        <Content><![CDATA[Plaintext test]]></Content>
        <MsgId>123456</MsgId>
        <AgentID>1</AgentID>
    </xml>"""
    
    timestamp = "1409659813"
    nonce = "test_nonce"
    
    import hashlib
    elements = [token, timestamp, nonce]
    elements.sort()
    signature = hashlib.sha1("".join(elements).encode()).hexdigest()
    
    result = dispatcher.handle_request(
        signature=signature,
        timestamp=timestamp,
        nonce=nonce,
        plaintext_xml=xml,
        validate_time=False
    )
    
    assert result == "Echo: Plaintext test"

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from wecom_core import (
    parse_xml_message,
    TextMessage,
    ImageMessage,
    EventMessage,
    LocationMessage,
    MessageRegistry,
    BaseMessage,
)
from wecom_core.exceptions import MessageParseError


def test_parse_text_message():
    xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[user123]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[text]]></MsgType>
        <Content><![CDATA[Hello World]]></Content>
        <MsgId>123456</MsgId>
        <AgentID>1</AgentID>
    </xml>"""
    
    message = parse_xml_message(xml)
    
    assert isinstance(message, TextMessage)
    assert message.from_user_name == "user123"
    assert message.content == "Hello World"
    assert message.msg_type == "text"
    assert message.msg_id == 123456


def test_parse_image_message():
    xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[user456]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[image]]></MsgType>
        <PicUrl><![CDATA[http://example.com/pic.jpg]]></PicUrl>
        <MediaId><![CDATA[media123]]></MediaId>
        <MsgId>789012</MsgId>
        <AgentID>1</AgentID>
    </xml>"""
    
    message = parse_xml_message(xml)
    
    assert isinstance(message, ImageMessage)
    assert message.pic_url == "http://example.com/pic.jpg"
    assert message.media_id == "media123"


def test_parse_event_message():
    xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[user789]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[event]]></MsgType>
        <Event><![CDATA[subscribe]]></Event>
        <AgentID>1</AgentID>
    </xml>"""
    
    message = parse_xml_message(xml)
    
    assert isinstance(message, EventMessage)
    assert message.event == "subscribe"
    assert message.msg_type == "event"


def test_parse_location_message():
    xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[user999]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[location]]></MsgType>
        <Location_X>23.134521</Location_X>
        <Location_Y>113.358803</Location_Y>
        <Scale>20</Scale>
        <Label><![CDATA[位置信息]]></Label>
        <MsgId>123456</MsgId>
        <AgentID>1</AgentID>
    </xml>"""
    
    message = parse_xml_message(xml)
    
    assert isinstance(message, LocationMessage)
    assert message.location_x == 23.134521
    assert message.location_y == 113.358803
    assert message.scale == 20


def test_custom_message_type():
    from dataclasses import dataclass
    
    @dataclass
    class CustomMessage(BaseMessage):
        custom_field: str = ""
        
        @classmethod
        def from_dict(cls, data):
            base = BaseMessage.from_dict(data)
            return cls(
                to_user_name=base.to_user_name,
                from_user_name=base.from_user_name,
                create_time=base.create_time,
                msg_type=base.msg_type,
                msg_id=base.msg_id,
                agent_id=base.agent_id,
                raw_data=base.raw_data,
                custom_field=data.get("CustomField", "")
            )
    
    registry = MessageRegistry()
    registry.register("custom", CustomMessage)
    
    xml = """<xml>
        <ToUserName><![CDATA[wx5823bf96d3bd56c7]]></ToUserName>
        <FromUserName><![CDATA[user_custom]]></FromUserName>
        <CreateTime>1409659813</CreateTime>
        <MsgType><![CDATA[custom]]></MsgType>
        <CustomField><![CDATA[custom_value]]></CustomField>
        <AgentID>1</AgentID>
    </xml>"""
    
    message = parse_xml_message(xml, registry)
    
    assert isinstance(message, CustomMessage)
    assert message.custom_field == "custom_value"


def test_parse_invalid_xml():
    invalid_xml = "<xml><invalid"
    
    with pytest.raises(MessageParseError):
        parse_xml_message(invalid_xml)

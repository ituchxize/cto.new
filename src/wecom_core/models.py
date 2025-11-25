import xml.etree.ElementTree as ET
from typing import Dict, Any, Optional, Type
from dataclasses import dataclass, field
from .exceptions import MessageParseError
from .logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class BaseMessage:
    to_user_name: str
    from_user_name: str
    create_time: int
    msg_type: str
    msg_id: Optional[int] = None
    agent_id: Optional[int] = None
    raw_data: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BaseMessage":
        return cls(
            to_user_name=data.get("ToUserName", ""),
            from_user_name=data.get("FromUserName", ""),
            create_time=int(data.get("CreateTime", 0)),
            msg_type=data.get("MsgType", ""),
            msg_id=int(data["MsgId"]) if data.get("MsgId") else None,
            agent_id=int(data["AgentID"]) if data.get("AgentID") else None,
            raw_data=data
        )


@dataclass
class TextMessage(BaseMessage):
    content: str = ""
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TextMessage":
        base = BaseMessage.from_dict(data)
        return cls(
            to_user_name=base.to_user_name,
            from_user_name=base.from_user_name,
            create_time=base.create_time,
            msg_type=base.msg_type,
            msg_id=base.msg_id,
            agent_id=base.agent_id,
            raw_data=base.raw_data,
            content=data.get("Content", "")
        )


@dataclass
class ImageMessage(BaseMessage):
    pic_url: str = ""
    media_id: str = ""
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ImageMessage":
        base = BaseMessage.from_dict(data)
        return cls(
            to_user_name=base.to_user_name,
            from_user_name=base.from_user_name,
            create_time=base.create_time,
            msg_type=base.msg_type,
            msg_id=base.msg_id,
            agent_id=base.agent_id,
            raw_data=base.raw_data,
            pic_url=data.get("PicUrl", ""),
            media_id=data.get("MediaId", "")
        )


@dataclass
class VoiceMessage(BaseMessage):
    media_id: str = ""
    format: str = ""
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "VoiceMessage":
        base = BaseMessage.from_dict(data)
        return cls(
            to_user_name=base.to_user_name,
            from_user_name=base.from_user_name,
            create_time=base.create_time,
            msg_type=base.msg_type,
            msg_id=base.msg_id,
            agent_id=base.agent_id,
            raw_data=base.raw_data,
            media_id=data.get("MediaId", ""),
            format=data.get("Format", "")
        )


@dataclass
class VideoMessage(BaseMessage):
    media_id: str = ""
    thumb_media_id: str = ""
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "VideoMessage":
        base = BaseMessage.from_dict(data)
        return cls(
            to_user_name=base.to_user_name,
            from_user_name=base.from_user_name,
            create_time=base.create_time,
            msg_type=base.msg_type,
            msg_id=base.msg_id,
            agent_id=base.agent_id,
            raw_data=base.raw_data,
            media_id=data.get("MediaId", ""),
            thumb_media_id=data.get("ThumbMediaId", "")
        )


@dataclass
class FileMessage(BaseMessage):
    media_id: str = ""
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "FileMessage":
        base = BaseMessage.from_dict(data)
        return cls(
            to_user_name=base.to_user_name,
            from_user_name=base.from_user_name,
            create_time=base.create_time,
            msg_type=base.msg_type,
            msg_id=base.msg_id,
            agent_id=base.agent_id,
            raw_data=base.raw_data,
            media_id=data.get("MediaId", "")
        )


@dataclass
class LocationMessage(BaseMessage):
    location_x: float = 0.0
    location_y: float = 0.0
    scale: int = 0
    label: str = ""
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LocationMessage":
        base = BaseMessage.from_dict(data)
        return cls(
            to_user_name=base.to_user_name,
            from_user_name=base.from_user_name,
            create_time=base.create_time,
            msg_type=base.msg_type,
            msg_id=base.msg_id,
            agent_id=base.agent_id,
            raw_data=base.raw_data,
            location_x=float(data.get("Location_X", 0.0)),
            location_y=float(data.get("Location_Y", 0.0)),
            scale=int(data.get("Scale", 0)),
            label=data.get("Label", "")
        )


@dataclass
class EventMessage(BaseMessage):
    event: str = ""
    event_key: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EventMessage":
        base = BaseMessage.from_dict(data)
        return cls(
            to_user_name=base.to_user_name,
            from_user_name=base.from_user_name,
            create_time=base.create_time,
            msg_type=base.msg_type,
            msg_id=base.msg_id,
            agent_id=base.agent_id,
            raw_data=base.raw_data,
            event=data.get("Event", ""),
            event_key=data.get("EventKey")
        )


class MessageRegistry:
    def __init__(self):
        self._registry: Dict[str, Type[BaseMessage]] = {
            "text": TextMessage,
            "image": ImageMessage,
            "voice": VoiceMessage,
            "video": VideoMessage,
            "file": FileMessage,
            "location": LocationMessage,
            "event": EventMessage,
        }
    
    def register(self, msg_type: str, message_class: Type[BaseMessage]):
        logger.info(f"Registering message type: {msg_type} -> {message_class.__name__}")
        self._registry[msg_type] = message_class
    
    def get(self, msg_type: str) -> Type[BaseMessage]:
        return self._registry.get(msg_type, BaseMessage)
    
    def list_types(self) -> list:
        return list(self._registry.keys())


_default_registry = MessageRegistry()


def register_message_type(msg_type: str, message_class: Type[BaseMessage]):
    _default_registry.register(msg_type, message_class)


def parse_xml_message(xml_string: str, registry: Optional[MessageRegistry] = None) -> BaseMessage:
    try:
        if registry is None:
            registry = _default_registry
        
        root = ET.fromstring(xml_string)
        
        data = {}
        for child in root:
            data[child.tag] = child.text if child.text else ""
        
        msg_type = data.get("MsgType", "").lower()
        
        message_class = registry.get(msg_type)
        
        logger.debug(f"Parsing message type: {msg_type} with class: {message_class.__name__}")
        
        return message_class.from_dict(data)
    
    except ET.ParseError as e:
        logger.error(f"XML parsing error: {e}")
        raise MessageParseError(f"Failed to parse XML: {e}") from e
    except Exception as e:
        logger.error(f"Message parsing error: {e}")
        raise MessageParseError(f"Failed to parse message: {e}") from e


def message_to_xml(message: BaseMessage) -> str:
    root = ET.Element("xml")
    
    ET.SubElement(root, "ToUserName").text = f"<![CDATA[{message.to_user_name}]]>"
    ET.SubElement(root, "FromUserName").text = f"<![CDATA[{message.from_user_name}]]>"
    ET.SubElement(root, "CreateTime").text = str(message.create_time)
    ET.SubElement(root, "MsgType").text = f"<![CDATA[{message.msg_type}]]>"
    
    if hasattr(message, "content"):
        ET.SubElement(root, "Content").text = f"<![CDATA[{message.content}]]>"
    
    return ET.tostring(root, encoding="unicode")

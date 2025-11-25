# 企业微信消息处理核心库

这是一个功能强大的Python库，用于处理企业微信（WeCom）的消息，支持内置的验证、加密/解密、消息解析和路由功能。

## 主要特性

- **配置管理**：可以从环境变量或`.env`文件中加载并验证WeCom的认证信息。
- **签名验证**：遵循WeCom规范，采用SHA1算法进行签名验证。
- **加密/解密**：使用AES-CBC加密算法进行加密/解密，并支持PKCS7填充，确保消息传输的安全性。
- **消息类型**：支持文本、图片、语音、视频、文件、位置和事件等多种类型的消息。
- **可扩展性**：允许注册自定义消息类型以适配特定业务需求。
- **消息路由**：根据消息类型将消息路由到相应的处理函数，支持插件机制。
- **结构化日志记录**：支持模块级别的日志记录，便于调试和监控。
- **异常处理**：针对各种错误情况提供了详细的异常处理机制。

## 安装方法

```bash
pip install -r requirements.txt
```

或者直接使用`pip`安装：

```bash
pip install pycryptodome python-dotenv
```

## 快速入门

### 1. 配置

创建一个`.env`文件（参考`.env.template`示例）：

```env
WECOM_CORP_ID=your_corp_id
WECOM_TOKEN=your_token
WECOM_AES_KEY=your_43_character_AES_key
WECOM_AGENT_ID=your_agent_id
```

加载配置：

```python
from wecom_core import WeComConfig

config = WeComConfig()  # 从`.env`文件自动加载配置
```

### 2. 签名验证

```python
from wecom_core import verify_signature, verify_request

# 基本签名验证
is_valid = verify_signature(token, timestamp, nonce, signature)

# 完整的请求验证（包括时间戳验证）
verify_request(token, timestamp, nonce, signature, encrypt_text)
```

### 3. 加密/解密

```python
from wecom_core import WXBizMsgCrypt

crypto = WXBizMsgCrypt(token, encoding_aes_key, corp_id)

# 解密传入的消息
plaintext, from_corp = crypto.decrypt(encrypted_text)

# 加密传出消息
encrypted = crypto.encrypt(plaintext_xml)
```

### 4. 消息解析

```python
from wecom_core import parse_xml_message, TextMessage

xml = """<xml>
    <ToUserName><![CDATA[corp_id]</ToUserName>
    <FromUserName><![CDATA[user_id]</FromUserName>
    <CreateTime>1409659813</>CreateTime>
    <MsgType><![CDATA[text]</MsgType>
    <Content><![CDATA[Hello!]</Content>
    <MsgId>123456</MsgId>
</xml>"""

message = parse_xml_message(xml)
if isinstance(message, TextMessage):
    print(message.content)
```

### 5. 消息路由

```python
from wecom_core import MessageDispatcher, TextMessage, EventMessage

dispatcher = MessageDispatcher(token, encoding_aes_key, corp_id)

# 注册消息处理函数
@dispatcher.message_handler("text")
def handle_text(message: TextMessage):
    return f"回复：{message.content}"

@dispatcher.event_handler("subscribe")
def handle_subscribe(message: EventMessage):
    return "欢迎订阅！"

# 注册默认处理函数
@dispatcher.default_handler()
def handle_default(message):
    return "消息已收到"

# 处理传入的请求
result = dispatcher.handle_request(
    signature=signature,
    timestamp=timestamp,
    nonce=nonce,
    encrypt_text=encrypted_msg
)
```

### 6. 自定义消息类型

```python
from dataclasses import dataclass
from wecom_core import BaseMessage, register_message_type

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

register_message_type("custom", CustomMessage)
```

## 架构

```
src/wecom_core/
├── __init__.py           # 公共API接口
├── config.py             # 配置模块
├── verification.py       # 签名验证模块
├── crypto.py            # 加密/解密模块
├── models.py            # 消息类型与解析模块
├── dispatcher.py        | 消息路由模块
│    ├── hooks.py          | （用于扩展消息处理逻辑）
├── exceptions.py        | 自定义异常处理
└── logging_config.py    | 日志配置模块
```

### 消息类型

- **TextMessage**：包含文本内容的普通消息。
- **ImageMessage**：包含图片URL和媒体ID的图片消息。
- **VoiceMessage**：包含语音文件ID和格式信息的语音消息。
- **VideoMessage**：包含视频文件ID和缩略图的视频消息。
- **FileMessage**：包含文件URL的文件消息。
- **LocationMessage**：包含位置的地理位置信息。
- **EventMessage**：用于发送事件通知（如订阅/取消订阅等）。

### 异常层次结构

```
WeComError
├── ConfigurationError
├── VerificationError
├── DecryptionError
├── Encryption

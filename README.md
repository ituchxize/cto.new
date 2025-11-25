# Enterprise WeChat Message Handler Core

A robust Python library for handling Enterprise WeChat (WeCom) messages with built-in verification, encryption/decryption, message parsing, and dispatching.

## Features

- **Configuration Management**: Load and validate WeCom credentials from environment variables or `.env` files
- **Signature Verification**: SHA1-based signature verification following WeCom specifications
- **Encryption/Decryption**: AES-CBC encryption/decryption with PKCS7 padding for secure message handling
- **Message Models**: Typed message models for text, image, voice, video, file, location, and event messages
- **Extensible Registry**: Register custom message types for specialized handling
- **Message Dispatcher**: Route messages to appropriate handlers based on type with pluggable hooks
- **Structured Logging**: Module-level logging for debugging and monitoring
- **Error Handling**: Comprehensive exception hierarchy for different failure scenarios

## Installation

```bash
pip install -r requirements.txt
```

Or with pip directly:

```bash
pip install pycryptodome python-dotenv
```

## Quick Start

### 1. Configuration

Create a `.env` file (see `.env.template`):

```env
WECOM_CORP_ID=your_corp_id
WECOM_TOKEN=your_token
WECOM_AES_KEY=your_43_character_aes_key
WECOM_AGENT_ID=your_agent_id
```

Load configuration:

```python
from wecom_core import WeComConfig

config = WeComConfig()  # Automatically loads from .env
```

### 2. Signature Verification

```python
from wecom_core import verify_signature, verify_request

# Basic signature verification
is_valid = verify_signature(token, timestamp, nonce, signature)

# Full request verification with timestamp validation
verify_request(token, timestamp, nonce, signature, encrypt_text)
```

### 3. Encryption/Decryption

```python
from wecom_core import WXBizMsgCrypt

crypto = WXBizMsgCrypt(token, encoding_aes_key, corp_id)

# Decrypt incoming message
plaintext, from_corp = crypto.decrypt(encrypted_text)

# Encrypt outgoing message
encrypted = crypto.encrypt(plaintext_xml)
```

### 4. Message Parsing

```python
from wecom_core import parse_xml_message, TextMessage

xml = """<xml>
    <ToUserName><![CDATA[corp_id]]></ToUserName>
    <FromUserName><![CDATA[user_id]]></FromUserName>
    <CreateTime>1409659813</CreateTime>
    <MsgType><![CDATA[text]]></MsgType>
    <Content><![CDATA[Hello!]]></Content>
    <MsgId>123456</MsgId>
</xml>"""

message = parse_xml_message(xml)
if isinstance(message, TextMessage):
    print(message.content)
```

### 5. Message Dispatching

```python
from wecom_core import MessageDispatcher, TextMessage, EventMessage

dispatcher = MessageDispatcher(token, encoding_aes_key, corp_id)

# Register message handlers
@dispatcher.message_handler("text")
def handle_text(message: TextMessage):
    return f"Echo: {message.content}"

@dispatcher.event_handler("subscribe")
def handle_subscribe(message: EventMessage):
    return "Welcome!"

# Register default handler
@dispatcher.default_handler()
def handle_default(message):
    return "Message received"

# Handle incoming request
result = dispatcher.handle_request(
    signature=signature,
    timestamp=timestamp,
    nonce=nonce,
    encrypt_text=encrypted_msg
)
```

### 6. Custom Message Types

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

## Architecture

### Module Structure

```
src/wecom_core/
├── __init__.py           # Public API exports
├── config.py             # Configuration loader
├── verification.py       # Signature verification
├── crypto.py            # Encryption/decryption
├── models.py            # Message models and parsing
├── dispatcher.py        # Message routing and dispatching
├── exceptions.py        # Custom exceptions
└── logging_config.py    # Logging setup
```

### Message Types

- **TextMessage**: Text messages with content
- **ImageMessage**: Image messages with URL and media ID
- **VoiceMessage**: Voice messages with media ID and format
- **VideoMessage**: Video messages with media ID and thumbnail
- **FileMessage**: File messages with media ID
- **LocationMessage**: Location messages with coordinates
- **EventMessage**: Event notifications (subscribe, unsubscribe, etc.)

### Exception Hierarchy

```
WeComError
├── ConfigurationError
├── VerificationError
├── DecryptionError
├── EncryptionError
└── MessageParseError
```

## Demo

Run the included demo to verify functionality:

```bash
python demo.py
```

The demo includes:
1. Signature verification
2. Encryption/decryption
3. Message parsing
4. Dispatcher usage
5. Full workflow simulation

## Integration Examples

### Flask

```python
from flask import Flask, request
from wecom_core import MessageDispatcher, WeComConfig

app = Flask(__name__)
config = WeComConfig()
dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)

@dispatcher.message_handler("text")
def handle_text(message):
    return f"Echo: {message.content}"

@app.route("/wecom/callback", methods=["POST"])
def wecom_callback():
    signature = request.args.get("msg_signature")
    timestamp = request.args.get("timestamp")
    nonce = request.args.get("nonce")
    
    encrypt_text = request.get_data(as_text=True)
    
    result = dispatcher.handle_request(
        signature=signature,
        timestamp=timestamp,
        nonce=nonce,
        encrypt_text=encrypt_text
    )
    
    return result or "success"
```

### FastAPI

```python
from fastapi import FastAPI, Query
from wecom_core import MessageDispatcher, WeComConfig

app = FastAPI()
config = WeComConfig()
dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)

@dispatcher.message_handler("text")
def handle_text(message):
    return f"Echo: {message.content}"

@app.post("/wecom/callback")
async def wecom_callback(
    msg_signature: str = Query(...),
    timestamp: str = Query(...),
    nonce: str = Query(...),
    body: str = None
):
    result = dispatcher.handle_request(
        signature=msg_signature,
        timestamp=timestamp,
        nonce=nonce,
        encrypt_text=body
    )
    
    return {"status": "success", "result": result}
```

## Development

### Running Tests

```bash
pytest tests/ -v
```

### Project Structure

The project follows modern Python packaging standards with:
- `pyproject.toml` for build configuration
- `src/` layout for better import isolation
- Type hints throughout for better IDE support
- Comprehensive logging for debugging

## License

This project is provided as-is for Enterprise WeChat integration purposes.

## Contributing

Contributions are welcome! Please ensure:
- Code follows existing patterns and conventions
- All new features include documentation
- Tests are added for new functionality
- Logging is included for debugging support

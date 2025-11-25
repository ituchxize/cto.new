# Enterprise WeChat Message Handler Core

A robust Python library for handling Enterprise WeChat (WeCom) messages with built-in verification, encryption/decryption, message parsing, and dispatching.

## Features

- **Configuration Management**: Load and validate WeCom credentials from environment variables or `.env` files
- **Signature Verification**: SHA1-based signature verification following WeCom specifications
- **Encryption/Decryption**: AES-CBC encryption/decryption with PKCS7 padding for secure message handling
- **Message Models**: Typed message models for text, image, voice, video, file, location, and event messages
- **Extensible Registry**: Register custom message types for specialized handling
- **Message Dispatcher**: Route messages to appropriate handlers based on type with pluggable hooks
- **Framework Adapters**: Ready-to-use HTTP endpoint adapters for Flask, Django, and FastAPI
- **Structured Logging**: Module-level logging for debugging and monitoring
- **Error Handling**: Comprehensive exception hierarchy for different failure scenarios

## Installation

### Core Library

```bash
pip install -r requirements.txt
```

Or with pip directly:

```bash
pip install pycryptodome python-dotenv
```

### With Framework Support

Install with support for your preferred web framework:

```bash
# Flask support
pip install -e ".[flask]"

# Django support
pip install -e ".[django]"

# FastAPI support
pip install -e ".[fastapi]"

# All frameworks
pip install -e ".[all]"

# Development dependencies
pip install -e ".[dev]"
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

## Framework Adapters

The library provides ready-to-use HTTP endpoint adapters for popular Python web frameworks. These adapters handle all the boilerplate code for:

- GET request verification (echo test)
- POST request message handling
- Signature verification and decryption
- Proper content-type and encoding handling
- Error handling and logging

### Flask Adapter

```python
from flask import Flask
from wecom_core import WeComConfig, MessageDispatcher, TextMessage
from wecom_core.adapters.flask_adapter import create_wecom_blueprint

app = Flask(__name__)
config = WeComConfig()
dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)

@dispatcher.message_handler("text")
def handle_text(message: TextMessage):
    return f"Echo: {message.content}"

# Create and register the blueprint
wecom_bp = create_wecom_blueprint(config=config, dispatcher=dispatcher)
app.register_blueprint(wecom_bp)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
```

**Installation:** `pip install -e ".[flask]"`

**Endpoints:**
- `GET /wechat/callback` - Verification endpoint
- `POST /wechat/callback` - Message handling endpoint

### Django Adapter

```python
# urls.py
from django.urls import path
from wecom_core.adapters.django_adapter import wecom_callback_view

urlpatterns = [
    path('wechat/callback/', wecom_callback_view, name='wecom_callback'),
]

# apps.py
from django.apps import AppConfig
from wecom_core import WeComConfig, MessageDispatcher, TextMessage
from wecom_core.adapters.django_adapter import setup_wecom_callback

class MyAppConfig(AppConfig):
    name = 'myapp'
    
    def ready(self):
        config = WeComConfig()
        dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)
        
        @dispatcher.message_handler("text")
        def handle_text(message: TextMessage):
            return f"Echo: {message.content}"
        
        setup_wecom_callback(config=config, dispatcher=dispatcher)
```

**Installation:** `pip install -e ".[django]"`

**Endpoints:**
- `GET /wechat/callback/` - Verification endpoint
- `POST /wechat/callback/` - Message handling endpoint

### FastAPI Adapter

```python
from fastapi import FastAPI
from wecom_core import WeComConfig, MessageDispatcher, TextMessage
from wecom_core.adapters.fastapi_adapter import create_wecom_router

app = FastAPI()
config = WeComConfig()
dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)

@dispatcher.message_handler("text")
def handle_text(message: TextMessage):
    return f"Echo: {message.content}"

# Create and include the router
wecom_router = create_wecom_router(config=config, dispatcher=dispatcher)
app.include_router(wecom_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**Installation:** `pip install -e ".[fastapi]"`

**Endpoints:**
- `GET /wechat/callback` - Verification endpoint
- `POST /wechat/callback` - Message handling endpoint
- `GET /docs` - Interactive API documentation (Swagger UI)

### Full Examples

Complete working examples for all frameworks are available in the [`examples/`](examples/) directory:

- **Flask:** [`examples/flask_app/`](examples/flask_app/)
- **Django:** [`examples/django_app/`](examples/django_app/)
- **FastAPI:** [`examples/fastapi_app/`](examples/fastapi_app/)

Each example includes:
- Complete application setup
- Message handler registration
- Test scripts and curl commands
- Framework-specific configuration
- Detailed README with instructions

See the [Examples README](examples/README.md) for more details.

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

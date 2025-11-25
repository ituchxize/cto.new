# Framework Adapters Guide

This document describes the HTTP endpoint adapters provided by wecom-core for integrating with popular Python web frameworks.

## Overview

The framework adapters provide ready-to-use HTTP endpoints that handle WeChat Enterprise callback requests. They abstract away the complexity of:

- **URL Verification**: Handling GET requests from WeChat to verify your callback URL
- **Message Reception**: Processing POST requests containing encrypted messages
- **Signature Verification**: Validating request signatures to ensure authenticity
- **Encryption/Decryption**: Handling AES-encrypted message payloads
- **Error Handling**: Returning appropriate HTTP status codes and error messages
- **Content Negotiation**: Setting correct content-types for responses

## Available Adapters

### Flask Adapter

**Module:** `wecom_core.adapters.flask_adapter`

**Installation:**
```bash
pip install -e ".[flask]"
```

**Features:**
- Blueprint support for modular applications
- Function view support for simple applications
- Compatible with Flask extensions and middleware
- Easy integration with existing Flask apps

**Usage:**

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

# Using Blueprint (recommended)
wecom_bp = create_wecom_blueprint(config=config, dispatcher=dispatcher)
app.register_blueprint(wecom_bp)

# Or using function view
from wecom_core.adapters.flask_adapter import create_wecom_view
callback_view = create_wecom_view(config=config, dispatcher=dispatcher)
app.add_url_rule('/wechat/callback', view_func=callback_view, methods=['GET', 'POST'])
```

**API:**

- `create_wecom_blueprint(config, dispatcher, url_prefix='/wechat', name='wecom')` - Returns a Flask Blueprint
- `create_wecom_view(config, dispatcher)` - Returns a view function

### Django Adapter

**Module:** `wecom_core.adapters.django_adapter`

**Installation:**
```bash
pip install -e ".[django]"
```

**Features:**
- CSRF exempt by default (required for WeChat callbacks)
- Global handler setup via AppConfig
- Custom view creation for multiple endpoints
- Compatible with Django REST Framework

**Usage:**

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

**API:**

- `wecom_callback_view` - Pre-configured view function using global handler
- `setup_wecom_callback(config, dispatcher)` - Configure the global handler
- `create_wecom_view(config, dispatcher)` - Create a custom view function

### FastAPI Adapter

**Module:** `wecom_core.adapters.fastapi_adapter`

**Installation:**
```bash
pip install -e ".[fastapi]"
```

**Features:**
- APIRouter support for modular applications
- Automatic API documentation (Swagger UI, ReDoc)
- Type validation with Pydantic
- Async support (handlers can be sync or async)
- OpenAPI schema generation

**Usage:**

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

wecom_router = create_wecom_router(config=config, dispatcher=dispatcher)
app.include_router(wecom_router)
```

**API:**

- `create_wecom_router(config, dispatcher, prefix='/wechat', tags=['wecom'])` - Returns a FastAPI APIRouter

## Common Patterns

### Message Handler Registration

All adapters use the same message handler registration pattern:

```python
from wecom_core import MessageDispatcher, TextMessage, EventMessage, ImageMessage

dispatcher = MessageDispatcher(token, aes_key, corp_id)

# Handle text messages
@dispatcher.message_handler("text")
def handle_text(message: TextMessage):
    print(f"Received: {message.content}")
    return f"Echo: {message.content}"

# Handle image messages
@dispatcher.message_handler("image")
def handle_image(message: ImageMessage):
    print(f"Image URL: {message.pic_url}")
    return "Image received"

# Handle events
@dispatcher.event_handler("subscribe")
def handle_subscribe(message: EventMessage):
    print(f"New subscriber: {message.from_user_name}")
    return "Welcome to our service!"

# Default handler for unregistered types
@dispatcher.default_handler()
def handle_default(message):
    print(f"Unhandled message type: {message.msg_type}")
    return "Message received"
```

### Configuration

All adapters accept configuration in two ways:

1. **Via WeComConfig object:**
```python
from wecom_core import WeComConfig

config = WeComConfig(
    corp_id="your_corp_id",
    token="your_token",
    aes_key="your_43_char_aes_key"
)
```

2. **Via environment variables (recommended):**
```bash
# .env file
WECOM_CORP_ID=your_corp_id
WECOM_TOKEN=your_token
WECOM_AES_KEY=your_43_char_aes_key
WECOM_AGENT_ID=your_agent_id
```

```python
config = WeComConfig()  # Automatically loads from .env
```

### Pre/Post Processing Hooks

Add custom processing before or after message handling:

```python
# Pre-processing hook (runs before handlers)
@dispatcher.add_pre_handler
def log_incoming(message):
    print(f"Incoming message from {message.from_user_name}")

# Post-processing hook (runs after handlers)
@dispatcher.add_post_handler
def log_result(message, result):
    print(f"Handler returned: {result}")
```

## Endpoint Behavior

### GET Request (Verification)

When WeChat verifies your callback URL, it sends a GET request with these parameters:

- `msg_signature` - Message signature
- `timestamp` - Request timestamp
- `nonce` - Random nonce
- `echostr` - Encrypted echo string

The adapter:
1. Decrypts the `echostr` parameter
2. Returns the decrypted string as plain text
3. Status code 200 on success, 400 on failure

**Example:**
```bash
GET /wechat/callback?msg_signature=xxx&timestamp=123&nonce=abc&echostr=encrypted
```

### POST Request (Message Handling)

When WeChat sends a message, it POSTs XML data with these query parameters:

- `msg_signature` - Message signature
- `timestamp` - Request timestamp
- `nonce` - Random nonce

The request body contains:
```xml
<xml>
    <Encrypt><![CDATA[encrypted_message_content]]></Encrypt>
</xml>
```

The adapter:
1. Verifies the signature
2. Extracts and decrypts the message
3. Parses the XML to a message object
4. Dispatches to the appropriate handler
5. Returns the handler result (or "success")
6. Status code 200 on success, 400/401/500 on errors

**Example:**
```bash
POST /wechat/callback?msg_signature=xxx&timestamp=123&nonce=abc
Content-Type: application/xml

<xml><Encrypt><![CDATA[...]]></Encrypt></xml>
```

## Error Handling

The adapters handle errors gracefully and return appropriate HTTP status codes:

- **200 OK** - Request processed successfully
- **400 Bad Request** - Missing parameters, invalid XML, or decryption failed
- **401 Unauthorized** - Signature verification failed
- **500 Internal Server Error** - Unexpected server error

Error responses include descriptive messages in the response body.

## Testing

### Manual Testing with curl

Generate test data using the included script:

```bash
cd examples
python test_callbacks.py --framework flask  # or django, fastapi
```

This outputs curl commands you can use to test your endpoints.

### Automated Testing

Example test using Python requests:

```python
import requests
import hashlib
from wecom_core import WXBizMsgCrypt

# Setup
token = "your_token"
aes_key = "your_aes_key"
corp_id = "your_corp_id"
crypto = WXBizMsgCrypt(token, aes_key, corp_id)

# Test verification
echostr = crypto.encrypt("test_echo")
timestamp = str(int(time.time()))
nonce = "test_nonce"
signature = hashlib.sha1("".join(sorted([token, timestamp, nonce, echostr])).encode()).hexdigest()

response = requests.get(
    "http://localhost:5000/wechat/callback",
    params={
        "msg_signature": signature,
        "timestamp": timestamp,
        "nonce": nonce,
        "echostr": echostr
    }
)

assert response.status_code == 200
assert response.text == "test_echo"
```

## Production Deployment

### Security Considerations

1. **HTTPS Required**: WeChat requires HTTPS for callback URLs in production
2. **Signature Verification**: Always enabled by default
3. **Timestamp Validation**: Enabled by default (5-minute window)
4. **Environment Variables**: Use secure secret management for credentials

### Performance Tips

1. **Use Production WSGI Servers**:
   - Flask: Gunicorn, uWSGI
   - Django: Gunicorn, uWSGI
   - FastAPI: Uvicorn with workers

2. **Enable Workers**:
```bash
# Flask/Django
gunicorn -w 4 -b 0.0.0.0:8000 app:app

# FastAPI
uvicorn app:app --workers 4 --host 0.0.0.0 --port 8000
```

3. **Use Async Handlers** (FastAPI):
```python
@dispatcher.message_handler("text")
async def handle_text(message: TextMessage):
    # Can use await here
    result = await some_async_operation()
    return result
```

4. **Add Caching**: Cache frequently accessed data
5. **Use Connection Pooling**: For database connections
6. **Monitor Performance**: Track response times and error rates

### Reverse Proxy Configuration

Example nginx configuration:

```nginx
upstream wecom_backend {
    server 127.0.0.1:8000;
}

server {
    listen 443 ssl;
    server_name your-domain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location /wechat/callback {
        proxy_pass http://wecom_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Troubleshooting

### Signature Verification Fails

- Check that your token matches the one in WeChat admin panel
- Verify timestamp is current (within 5 minutes)
- Ensure parameters are URL-encoded correctly

### Decryption Fails

- Verify AES key is exactly 43 characters
- Check that corp_id matches your Enterprise WeChat corp ID
- Ensure encrypted message is base64-encoded

### Import Errors

- Install the framework extras: `pip install -e ".[flask]"`
- Check Python version compatibility (requires Python 3.8+)

### CSRF Errors (Django)

- The adapter includes `@csrf_exempt` by default
- If using custom views, ensure they're also exempt

## Examples

Complete working examples are available in the `examples/` directory:

- **Flask**: `examples/flask_app/`
- **Django**: `examples/django_app/`
- **FastAPI**: `examples/fastapi_app/`

Each includes:
- Full application setup
- Handler registration
- Test scripts
- Detailed documentation

See the [Examples README](examples/README.md) for more details.

## API Reference

### WeComCallbackHandler

Base handler class used by all adapters.

```python
from wecom_core.adapters import WeComCallbackHandler

handler = WeComCallbackHandler(
    token="your_token",
    encoding_aes_key="your_aes_key",
    corp_id="your_corp_id",
    dispatcher=optional_custom_dispatcher
)

# Handle verification (GET)
response_text, status_code = handler.handle_verification(
    msg_signature, timestamp, nonce, echostr
)

# Handle message (POST)
response_text, status_code = handler.handle_message(
    msg_signature, timestamp, nonce, post_data
)
```

### Adapter Functions

Each adapter provides factory functions that create and configure endpoints:

**Flask:**
- `create_wecom_blueprint(config, dispatcher, url_prefix, name)`
- `create_wecom_view(config, dispatcher)`

**Django:**
- `wecom_callback_view` - Pre-configured view
- `setup_wecom_callback(config, dispatcher)` - Configure global handler
- `create_wecom_view(config, dispatcher)` - Create custom view

**FastAPI:**
- `create_wecom_router(config, dispatcher, prefix, tags)`

## Support

For issues, questions, or contributions:

1. Check the main [README.md](README.md)
2. Review the [ARCHITECTURE.md](ARCHITECTURE.md) document
3. See example applications in `examples/`
4. Open an issue on the project repository

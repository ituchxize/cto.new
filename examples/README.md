# Framework Adapter Examples

This directory contains example implementations for using wecom-core with popular Python web frameworks.

## Available Examples

### 1. Flask (`flask_app/`)
A minimal Flask application using the wecom-core Flask adapter.

- **Port:** 5000
- **Endpoint:** `/wechat/callback`
- **Run:** `cd flask_app && python app.py`

[See Flask Example README](flask_app/README.md)

### 2. Django (`django_app/`)
A Django project using the wecom-core Django adapter.

- **Port:** 8000
- **Endpoint:** `/wechat/callback/`
- **Run:** `cd django_app && python manage.py runserver 0.0.0.0:8000`

[See Django Example README](django_app/README.md)

### 3. FastAPI (`fastapi_app/`)
A FastAPI application using the wecom-core FastAPI adapter with automatic API documentation.

- **Port:** 8000
- **Endpoint:** `/wechat/callback`
- **Run:** `cd fastapi_app && python app.py`

[See FastAPI Example README](fastapi_app/README.md)

## Quick Start

### 1. Install Dependencies

Choose the framework you want to use:

```bash
# For Flask
pip install -e "../[flask]"

# For Django
pip install -e "../[django]"

# For FastAPI
pip install -e "../[fastapi]"

# Or install all frameworks
pip install -e "../[all]"
```

### 2. Configure Environment

Create a `.env` file in the project root (one level up from examples/):

```env
WECOM_CORP_ID=your_corp_id
WECOM_TOKEN=your_token
WECOM_AES_KEY=your_43_char_aes_key
WECOM_AGENT_ID=your_agent_id
```

For testing, you can use these example values:

```env
WECOM_CORP_ID=wx5823bf96d3bd56c7
WECOM_TOKEN=QDG6eK
WECOM_AES_KEY=jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C
WECOM_AGENT_ID=1
```

### 3. Run an Example Server

```bash
# Flask
cd flask_app
python app.py

# Django
cd django_app
python manage.py runserver 0.0.0.0:8000

# FastAPI
cd fastapi_app
python app.py
```

## Testing the Endpoints

### Using the Test Script

The `test_callbacks.py` script generates valid test requests:

```bash
# Generate test data for Flask (port 5000)
python test_callbacks.py --framework flask

# Generate test data for Django (port 8000)
python test_callbacks.py --framework django

# Generate test data for FastAPI (port 8000)
python test_callbacks.py --framework fastapi
```

This will output:
- curl commands you can copy and paste
- Python test script with requests
- Configuration instructions

### Manual Testing with curl

#### Verification (GET Request)

```bash
curl "http://localhost:5000/wechat/callback?msg_signature=SIGNATURE&timestamp=TIMESTAMP&nonce=NONCE&echostr=ENCRYPTED_ECHOSTR"
```

#### Message Handling (POST Request)

```bash
curl -X POST "http://localhost:5000/wechat/callback?msg_signature=SIGNATURE&timestamp=TIMESTAMP&nonce=NONCE" \
  -H "Content-Type: application/xml" \
  -d '<xml><Encrypt><![CDATA[ENCRYPTED_MESSAGE]]></Encrypt></xml>'
```

### Testing with Python requests

```python
import requests

# Test verification
response = requests.get(
    "http://localhost:5000/wechat/callback",
    params={
        "msg_signature": "...",
        "timestamp": "...",
        "nonce": "...",
        "echostr": "..."
    }
)
print(response.text)

# Test message
response = requests.post(
    "http://localhost:5000/wechat/callback",
    params={
        "msg_signature": "...",
        "timestamp": "...",
        "nonce": "..."
    },
    data='<xml><Encrypt><![CDATA[...]]></Encrypt></xml>',
    headers={"Content-Type": "application/xml"}
)
print(response.text)
```

## Common Integration Patterns

### Message Handlers

All examples register message handlers with the dispatcher:

```python
from wecom_core import MessageDispatcher, TextMessage, EventMessage

dispatcher = MessageDispatcher(token, aes_key, corp_id)

@dispatcher.message_handler("text")
def handle_text(message: TextMessage):
    print(f"Received: {message.content}")
    return f"Echo: {message.content}"

@dispatcher.event_handler("subscribe")
def handle_subscribe(message: EventMessage):
    print(f"New subscriber: {message.from_user_name}")
    return "Welcome!"

@dispatcher.default_handler()
def handle_default(message):
    print(f"Unknown type: {message.msg_type}")
    return "Message received"
```

### Adapter Usage

Each framework has a simple adapter function:

**Flask:**
```python
from wecom_core.adapters.flask_adapter import create_wecom_blueprint

bp = create_wecom_blueprint(config=config, dispatcher=dispatcher)
app.register_blueprint(bp)
```

**Django:**
```python
from wecom_core.adapters.django_adapter import wecom_callback_view

urlpatterns = [
    path('wechat/callback/', wecom_callback_view),
]
```

**FastAPI:**
```python
from wecom_core.adapters.fastapi_adapter import create_wecom_router

router = create_wecom_router(config=config, dispatcher=dispatcher)
app.include_router(router)
```

## Framework-Specific Features

### Flask
- Blueprint support for modular apps
- Function view support for simple apps
- Compatible with Flask extensions

### Django
- CSRF exempt by default (required for WeChat)
- Global handler setup via AppConfig
- Custom view creation for multiple endpoints

### FastAPI
- Automatic API documentation (Swagger UI, ReDoc)
- Async support
- Type validation with Pydantic
- OpenAPI schema generation

## Troubleshooting

### Port Already in Use

If you get "Address already in use" error:

```bash
# Find process using the port
lsof -i :5000  # or :8000

# Kill the process
kill -9 <PID>
```

### Import Errors

Make sure you've installed the package with the framework extra:

```bash
pip install -e "../[flask]"  # or django, fastapi, all
```

### Configuration Errors

Verify your `.env` file is in the correct location (project root) and contains all required fields:

- `WECOM_CORP_ID`
- `WECOM_TOKEN`
- `WECOM_AES_KEY` (must be exactly 43 characters)

### Signature Verification Fails

- Check that your token matches the one in Enterprise WeChat admin panel
- Verify timestamp is current (within 5 minutes by default)
- Ensure the signature is calculated correctly

## Production Deployment

### Flask
```bash
# Using gunicorn
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Django
```bash
# Using gunicorn
pip install gunicorn
gunicorn wecom_project.wsgi:application -b 0.0.0.0:8000
```

### FastAPI
```bash
# Using uvicorn with workers
uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
```

## Next Steps

1. Review the framework-specific README files for detailed usage
2. Customize the message handlers for your use case
3. Add logging, monitoring, and error handling
4. Configure reverse proxy (nginx, traefik) for production
5. Set up SSL/TLS certificates for HTTPS
6. Configure proper environment variable management
7. Implement rate limiting and request validation

## Support

For issues or questions:
- Check the main project README
- Review the ARCHITECTURE.md document
- Open an issue on the project repository

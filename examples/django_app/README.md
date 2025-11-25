# Django WeChat Callback Example

This example demonstrates how to use the WeChat callback adapter with Django.

## Installation

```bash
# Install wecom-core with Django support
pip install -e "../../[django]"
```

## Configuration

Create a `.env` file in the project root (two levels up):

```env
WECOM_CORP_ID=your_corp_id
WECOM_TOKEN=your_token
WECOM_AES_KEY=your_43_char_aes_key
WECOM_AGENT_ID=your_agent_id
```

## Running the Server

```bash
python manage.py runserver 0.0.0.0:8000
```

The server will start on `http://localhost:8000`.

## Project Structure

```
django_app/
├── manage.py
├── wecom_project/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── apps.py
└── README.md
```

## Endpoints

- `GET /wechat/callback/` - WeChat verification endpoint
- `POST /wechat/callback/` - Message handling endpoint
- `GET /health/` - Health check endpoint

## Testing with curl

### Test Verification (GET)

```bash
# Example test - you'll need valid parameters from WeChat
curl "http://localhost:8000/wechat/callback/?msg_signature=SIGNATURE&timestamp=1234567890&nonce=NONCE&echostr=ENCRYPTED_ECHOSTR"
```

### Test Message Handling (POST)

```bash
curl -X POST "http://localhost:8000/wechat/callback/?msg_signature=SIGNATURE&timestamp=1234567890&nonce=NONCE" \
  -H "Content-Type: application/xml" \
  -d '<xml><Encrypt><![CDATA[ENCRYPTED_MESSAGE]]></Encrypt></xml>'
```

## Integration Methods

### Method 1: Using the Global View (Recommended)

This is the simplest method, used in this example:

**urls.py:**
```python
from django.urls import path
from wecom_core.adapters.django_adapter import wecom_callback_view

urlpatterns = [
    path('wechat/callback/', wecom_callback_view, name='wecom_callback'),
]
```

**apps.py:**
```python
from django.apps import AppConfig
from wecom_core import WeComConfig, MessageDispatcher
from wecom_core.adapters.django_adapter import setup_wecom_callback

class WecomCallbackConfig(AppConfig):
    name = 'your_app'
    
    def ready(self):
        config = WeComConfig()
        dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)
        
        # Register your handlers
        @dispatcher.message_handler("text")
        def handle_text(message):
            return f"Echo: {message.content}"
        
        # Setup the global handler
        setup_wecom_callback(config=config, dispatcher=dispatcher)
```

### Method 2: Using a Custom View

Create your own view with a custom dispatcher:

**views.py:**
```python
from wecom_core import WeComConfig, MessageDispatcher
from wecom_core.adapters.django_adapter import create_wecom_view

config = WeComConfig()
dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)

# Register handlers
@dispatcher.message_handler("text")
def handle_text(message):
    return f"Echo: {message.content}"

# Create custom view
wecom_callback = create_wecom_view(config=config, dispatcher=dispatcher)
```

**urls.py:**
```python
from django.urls import path
from .views import wecom_callback

urlpatterns = [
    path('wechat/callback/', wecom_callback, name='wecom_callback'),
]
```

## Handler Registration

Register message and event handlers with the dispatcher:

```python
@dispatcher.message_handler("text")
def handle_text_message(message: TextMessage):
    return f"Echo: {message.content}"

@dispatcher.event_handler("subscribe")
def handle_subscribe(message: EventMessage):
    return "Welcome!"

@dispatcher.default_handler()
def handle_default(message):
    return "Message received"
```

## Important Notes

- The view is decorated with `@csrf_exempt` to allow WeChat POST requests
- Make sure to configure your `.env` file with valid credentials
- The handler setup should be done in the `AppConfig.ready()` method to ensure it runs once when Django starts

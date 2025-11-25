# Flask WeChat Callback Example

This example demonstrates how to use the WeChat callback adapter with Flask.

## Installation

```bash
# Install wecom-core with Flask support
pip install -e "../../[flask]"
```

## Configuration

Create a `.env` file in the project root:

```env
WECOM_CORP_ID=your_corp_id
WECOM_TOKEN=your_token
WECOM_AES_KEY=your_43_char_aes_key
WECOM_AGENT_ID=your_agent_id
```

## Running the Server

```bash
python app.py
```

The server will start on `http://localhost:5000`.

## Endpoints

- `GET /wechat/callback` - WeChat verification endpoint
- `POST /wechat/callback` - Message handling endpoint
- `GET /health` - Health check endpoint

## Testing with curl

### Test Verification (GET)

For testing, you need to generate a valid signature. Here's a test script:

```bash
# This is an example - you'll need valid parameters from WeChat
curl "http://localhost:5000/wechat/callback?msg_signature=SIGNATURE&timestamp=1234567890&nonce=NONCE&echostr=ENCRYPTED_ECHOSTR"
```

### Test Message Handling (POST)

```bash
curl -X POST "http://localhost:5000/wechat/callback?msg_signature=SIGNATURE&timestamp=1234567890&nonce=NONCE" \
  -H "Content-Type: application/xml" \
  -d '<xml><Encrypt><![CDATA[ENCRYPTED_MESSAGE]]></Encrypt></xml>'
```

## Using with Blueprint

The example uses `create_wecom_blueprint()` which returns a Flask Blueprint:

```python
from wecom_core.adapters.flask_adapter import create_wecom_blueprint

wecom_bp = create_wecom_blueprint(
    config=config,
    dispatcher=dispatcher,
    url_prefix="/wechat",  # Customize URL prefix
    name="wecom"  # Blueprint name
)

app.register_blueprint(wecom_bp)
```

## Using with Function View

Alternatively, you can use a function view:

```python
from wecom_core.adapters.flask_adapter import create_wecom_view

callback_view = create_wecom_view(config=config, dispatcher=dispatcher)

app.add_url_rule(
    "/wechat/callback",
    view_func=callback_view,
    methods=["GET", "POST"]
)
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

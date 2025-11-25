# FastAPI WeChat Callback Example

This example demonstrates how to use the WeChat callback adapter with FastAPI.

## Installation

```bash
# Install wecom-core with FastAPI support
pip install -e "../../[fastapi]"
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

Or with uvicorn directly:

```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

The server will start on `http://localhost:8000`.

## Endpoints

- `GET /wechat/callback` - WeChat verification endpoint
- `POST /wechat/callback` - Message handling endpoint
- `GET /health` - Health check endpoint
- `GET /docs` - Interactive API documentation (Swagger UI)
- `GET /redoc` - Alternative API documentation (ReDoc)

## Testing with curl

### Test Verification (GET)

```bash
# Example test - you'll need valid parameters from WeChat
curl "http://localhost:8000/wechat/callback?msg_signature=SIGNATURE&timestamp=1234567890&nonce=NONCE&echostr=ENCRYPTED_ECHOSTR"
```

### Test Message Handling (POST)

```bash
curl -X POST "http://localhost:8000/wechat/callback?msg_signature=SIGNATURE&timestamp=1234567890&nonce=NONCE" \
  -H "Content-Type: application/xml" \
  -d '<xml><Encrypt><![CDATA[ENCRYPTED_MESSAGE]]></Encrypt></xml>'
```

## Using with Router

The example uses `create_wecom_router()` which returns a FastAPI APIRouter:

```python
from wecom_core.adapters.fastapi_adapter import create_wecom_router

wecom_router = create_wecom_router(
    config=config,
    dispatcher=dispatcher,
    prefix="/wechat",  # Customize URL prefix
    tags=["wecom"]  # API documentation tags
)

app.include_router(wecom_router)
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

## Interactive Documentation

FastAPI provides automatic interactive API documentation at:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

You can test the endpoints directly from the browser!

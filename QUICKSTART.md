# Quick Start Guide

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd wecom-core

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e .
```

## Configuration

1. Create a `.env` file from the template:
```bash
cp .env.template .env
```

2. Edit `.env` with your WeCom credentials:
```env
WECOM_CORP_ID=your_corp_id
WECOM_TOKEN=your_token
WECOM_AES_KEY=your_43_character_aes_key
WECOM_AGENT_ID=your_agent_id
```

## Basic Usage

### 1. Simple Echo Bot

```python
from wecom_core import WeComConfig, MessageDispatcher, setup_logging

# Setup
setup_logging()
config = WeComConfig()
dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)

# Register handler
@dispatcher.message_handler("text")
def echo(message):
    return f"You said: {message.content}"

# Handle request
result = dispatcher.handle_request(
    signature=signature,
    timestamp=timestamp,
    nonce=nonce,
    encrypt_text=encrypted_msg
)
```

### 2. Flask Integration

```python
from flask import Flask, request
from wecom_core import WeComConfig, MessageDispatcher

app = Flask(__name__)
config = WeComConfig()
dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)

@dispatcher.message_handler("text")
def handle_text(message):
    return f"Echo: {message.content}"

@app.route("/wecom/callback", methods=["POST"])
def callback():
    result = dispatcher.handle_request(
        signature=request.args["msg_signature"],
        timestamp=request.args["timestamp"],
        nonce=request.args["nonce"],
        encrypt_text=request.get_data(as_text=True)
    )
    return result or "success"

if __name__ == "__main__":
    app.run()
```

### 3. FastAPI Integration

```python
from fastapi import FastAPI, Query, Body
from wecom_core import WeComConfig, MessageDispatcher

app = FastAPI()
config = WeComConfig()
dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)

@dispatcher.message_handler("text")
def handle_text(message):
    return f"Echo: {message.content}"

@app.post("/wecom/callback")
async def callback(
    msg_signature: str = Query(...),
    timestamp: str = Query(...),
    nonce: str = Query(...),
    body: str = Body(...)
):
    return dispatcher.handle_request(
        signature=msg_signature,
        timestamp=timestamp,
        nonce=nonce,
        encrypt_text=body
    )
```

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_dispatcher.py -v

# Run with coverage
pytest tests/ --cov=wecom_core
```

## Demo

```bash
# Run the comprehensive demo
python demo.py

# View integration examples
python examples_integration.py
```

## Common Tasks

### Add Custom Message Type

```python
from dataclasses import dataclass
from wecom_core import BaseMessage, register_message_type

@dataclass
class LinkMessage(BaseMessage):
    url: str = ""
    title: str = ""
    
    @classmethod
    def from_dict(cls, data):
        base = BaseMessage.from_dict(data)
        return cls(
            **base.__dict__,
            url=data.get("Url", ""),
            title=data.get("Title", "")
        )

register_message_type("link", LinkMessage)

@dispatcher.message_handler("link")
def handle_link(message: LinkMessage):
    return f"Link: {message.title} - {message.url}"
```

### Add Middleware Hooks

```python
# Pre-processing
def log_incoming(message):
    logger.info(f"Incoming: {message.msg_type}")

dispatcher.add_pre_handler(log_incoming)

# Post-processing
def log_result(message, result):
    logger.info(f"Result: {result}")

dispatcher.add_post_handler(log_result)
```

### Handle Events

```python
@dispatcher.event_handler("subscribe")
def handle_subscribe(message):
    return "Thanks for subscribing!"

@dispatcher.event_handler("click")
def handle_menu_click(message):
    key = message.event_key
    if key == "MENU_1":
        return "You clicked menu 1"
    return "Menu clicked"
```

## Troubleshooting

### Signature Verification Failed
- Check that token matches WeCom backend configuration
- Verify timestamp is within 5 minutes
- Ensure signature parameter name is correct (msg_signature vs signature)

### Decryption Failed
- Verify AES key is exactly 43 characters
- Check that corp_id matches
- Ensure message is base64 encoded

### Import Errors
- Make sure you've installed the package: `pip install -e .`
- Activate virtual environment if using one
- Check Python version (>=3.8 required)

## Next Steps

- Read [ARCHITECTURE.md](ARCHITECTURE.md) for technical details
- See [README.md](README.md) for comprehensive documentation
- Check [examples_integration.py](examples_integration.py) for more examples
- Review [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) for complete feature list

## Support

For issues or questions:
1. Check the documentation in this repository
2. Review the demo.py examples
3. Examine the unit tests in tests/ directory

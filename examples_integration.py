#!/usr/bin/env python3
"""
Integration examples for various Python web frameworks
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from wecom_core import (
    WeComConfig,
    MessageDispatcher,
    TextMessage,
    ImageMessage,
    EventMessage,
    setup_logging,
)


def setup_common_handlers(dispatcher):
    @dispatcher.message_handler("text")
    def handle_text(message: TextMessage):
        return f"You said: {message.content}"
    
    @dispatcher.message_handler("image")
    def handle_image(message: ImageMessage):
        return f"Received image: {message.media_id}"
    
    @dispatcher.event_handler("subscribe")
    def handle_subscribe(message: EventMessage):
        return "Thanks for subscribing!"
    
    @dispatcher.event_handler("unsubscribe")
    def handle_unsubscribe(message: EventMessage):
        return "Sorry to see you go!"
    
    @dispatcher.default_handler()
    def handle_default(message):
        return f"Received {message.msg_type} message"


def flask_example():
    """Flask integration example"""
    print("\n=== Flask Integration Example ===\n")
    
    example_code = '''
from flask import Flask, request
from wecom_core import WeComConfig, MessageDispatcher, setup_logging

app = Flask(__name__)
setup_logging()

config = WeComConfig()
dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)

# Register your handlers
@dispatcher.message_handler("text")
def handle_text(message):
    return f"Echo: {message.content}"

@app.route("/wecom/callback", methods=["GET", "POST"])
def wecom_callback():
    signature = request.args.get("msg_signature")
    timestamp = request.args.get("timestamp")
    nonce = request.args.get("nonce")
    
    if request.method == "GET":
        # Verification request
        echostr = request.args.get("echostr")
        # In production, verify and decrypt echostr
        return echostr
    
    # Handle message
    encrypt_text = request.get_data(as_text=True)
    
    try:
        result = dispatcher.handle_request(
            signature=signature,
            timestamp=timestamp,
            nonce=nonce,
            encrypt_text=encrypt_text
        )
        return result or "success"
    except Exception as e:
        app.logger.error(f"Error handling WeCom message: {e}")
        return "error", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
'''
    
    print(example_code)


def fastapi_example():
    """FastAPI integration example"""
    print("\n=== FastAPI Integration Example ===\n")
    
    example_code = '''
from fastapi import FastAPI, Query, Body, HTTPException
from wecom_core import WeComConfig, MessageDispatcher, setup_logging

app = FastAPI()
setup_logging()

config = WeComConfig()
dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)

# Register your handlers
@dispatcher.message_handler("text")
def handle_text(message):
    return f"Echo: {message.content}"

@app.get("/wecom/callback")
async def verify_callback(
    msg_signature: str = Query(...),
    timestamp: str = Query(...),
    nonce: str = Query(...),
    echostr: str = Query(...)
):
    # In production, verify and decrypt echostr
    return echostr

@app.post("/wecom/callback")
async def handle_callback(
    msg_signature: str = Query(...),
    timestamp: str = Query(...),
    nonce: str = Query(...),
    body: str = Body(...)
):
    try:
        result = dispatcher.handle_request(
            signature=msg_signature,
            timestamp=timestamp,
            nonce=nonce,
            encrypt_text=body
        )
        return {"status": "success", "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
'''
    
    print(example_code)


def django_example():
    """Django integration example"""
    print("\n=== Django Integration Example ===\n")
    
    example_code = '''
# views.py
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from wecom_core import WeComConfig, MessageDispatcher, setup_logging
import logging

logger = logging.getLogger(__name__)
setup_logging()

config = WeComConfig()
dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)

# Register your handlers
@dispatcher.message_handler("text")
def handle_text(message):
    return f"Echo: {message.content}"

@csrf_exempt
def wecom_callback(request):
    signature = request.GET.get("msg_signature")
    timestamp = request.GET.get("timestamp")
    nonce = request.GET.get("nonce")
    
    if request.method == "GET":
        # Verification request
        echostr = request.GET.get("echostr")
        # In production, verify and decrypt echostr
        return HttpResponse(echostr)
    
    # Handle POST message
    try:
        encrypt_text = request.body.decode("utf-8")
        
        result = dispatcher.handle_request(
            signature=signature,
            timestamp=timestamp,
            nonce=nonce,
            encrypt_text=encrypt_text
        )
        
        return HttpResponse(result or "success")
    except Exception as e:
        logger.error(f"Error handling WeCom message: {e}")
        return HttpResponse("error", status=500)

# urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("wecom/callback", views.wecom_callback, name="wecom_callback"),
]
'''
    
    print(example_code)


def advanced_example():
    """Advanced usage with hooks and custom types"""
    print("\n=== Advanced Usage Example ===\n")
    
    example_code = '''
from wecom_core import (
    WeComConfig,
    MessageDispatcher,
    BaseMessage,
    register_message_type,
    setup_logging,
)
from dataclasses import dataclass
import logging

setup_logging()
logger = logging.getLogger(__name__)

config = WeComConfig()
dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)

# Custom message type
@dataclass
class LinkMessage(BaseMessage):
    title: str = ""
    description: str = ""
    url: str = ""
    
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
            title=data.get("Title", ""),
            description=data.get("Description", ""),
            url=data.get("Url", "")
        )

# Register custom type
register_message_type("link", LinkMessage)

# Add pre-processing hook
def log_incoming(message):
    logger.info(f"Incoming {message.msg_type} from {message.from_user_name}")

dispatcher.add_pre_handler(log_incoming)

# Add post-processing hook
def log_result(message, result):
    logger.info(f"Handler returned: {result}")

dispatcher.add_post_handler(log_result)

# Register handlers
@dispatcher.message_handler("text")
def handle_text(message):
    # Business logic here
    return process_text_message(message)

@dispatcher.message_handler("link")
def handle_link(message: LinkMessage):
    # Custom type handling
    return f"Link received: {message.title} - {message.url}"

@dispatcher.event_handler("click")
def handle_menu_click(message):
    # Handle menu clicks
    key = message.event_key
    return handle_menu_action(key)

@dispatcher.default_handler()
def handle_unknown(message):
    logger.warning(f"Unhandled message type: {message.msg_type}")
    return "Message received"

# Error handling wrapper
def safe_handle_request(signature, timestamp, nonce, encrypt_text):
    try:
        return dispatcher.handle_request(
            signature=signature,
            timestamp=timestamp,
            nonce=nonce,
            encrypt_text=encrypt_text
        )
    except Exception as e:
        logger.error(f"Failed to handle request: {e}", exc_info=True)
        return "error"
'''
    
    print(example_code)


def main():
    print("=" * 70)
    print("WeCom Core - Integration Examples")
    print("=" * 70)
    
    flask_example()
    fastapi_example()
    django_example()
    advanced_example()
    
    print("\n" + "=" * 70)
    print("For more details, see README.md and ARCHITECTURE.md")
    print("=" * 70)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))

from fastapi import FastAPI
from wecom_core import WeComConfig, MessageDispatcher, TextMessage, EventMessage, setup_logging
from wecom_core.adapters.fastapi_adapter import create_wecom_router

setup_logging()

app = FastAPI(title="FastAPI WeChat Callback Server")

config = WeComConfig()
dispatcher = MessageDispatcher(config.token, config.aes_key, config.corp_id)


@dispatcher.message_handler("text")
def handle_text_message(message: TextMessage):
    print(f"Received text: {message.content}")
    return f"Echo: {message.content}"


@dispatcher.event_handler("subscribe")
def handle_subscribe(message: EventMessage):
    print(f"New subscriber: {message.from_user_name}")
    return "Welcome to our service!"


@dispatcher.default_handler()
def handle_default(message):
    print(f"Received message type: {message.msg_type}")
    return "Message received"


wecom_router = create_wecom_router(config=config, dispatcher=dispatcher)
app.include_router(wecom_router)


@app.get("/")
async def root():
    return {"message": "FastAPI WeChat Callback Server is running!"}


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "wecom-fastapi"}


if __name__ == "__main__":
    import uvicorn
    print("="*60)
    print("FastAPI WeChat Callback Server")
    print("="*60)
    print(f"Callback URL: http://localhost:8000/wechat/callback")
    print(f"Health check: http://localhost:8000/health")
    print(f"API docs: http://localhost:8000/docs")
    print("="*60)
    uvicorn.run(app, host="0.0.0.0", port=8000)

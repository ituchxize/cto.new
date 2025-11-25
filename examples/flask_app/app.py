#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))

from flask import Flask
from wecom_core import WeComConfig, MessageDispatcher, TextMessage, EventMessage, setup_logging
from wecom_core.adapters.flask_adapter import create_wecom_blueprint

setup_logging()

app = Flask(__name__)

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


wecom_bp = create_wecom_blueprint(config=config, dispatcher=dispatcher)
app.register_blueprint(wecom_bp)


@app.route("/")
def index():
    return "Flask WeChat Callback Server is running!"


@app.route("/health")
def health():
    return {"status": "healthy", "service": "wecom-flask"}


if __name__ == "__main__":
    print("="*60)
    print("Flask WeChat Callback Server")
    print("="*60)
    print(f"Callback URL: http://localhost:5000/wechat/callback")
    print(f"Health check: http://localhost:5000/health")
    print("="*60)
    app.run(host="0.0.0.0", port=5000, debug=True)

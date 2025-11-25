import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../src"))

from django.apps import AppConfig
from wecom_core import WeComConfig, MessageDispatcher, TextMessage, EventMessage, setup_logging
from wecom_core.adapters.django_adapter import setup_wecom_callback


class WecomCallbackConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'wecom_project'
    
    def ready(self):
        setup_logging()
        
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
        
        setup_wecom_callback(config=config, dispatcher=dispatcher)
        
        print("="*60)
        print("Django WeChat Callback Server")
        print("="*60)
        print("WeChat handlers registered successfully!")
        print("="*60)

from typing import Optional
from flask import Blueprint, request, Response
from ..config import WeComConfig
from ..dispatcher import MessageDispatcher
from ..logging_config import get_logger
from . import WeComCallbackHandler

logger = get_logger(__name__)


def create_wecom_blueprint(
    config: Optional[WeComConfig] = None,
    dispatcher: Optional[MessageDispatcher] = None,
    url_prefix: str = "/wechat",
    name: str = "wecom"
) -> Blueprint:
    if config is None:
        config = WeComConfig()
    
    if dispatcher is None:
        dispatcher = MessageDispatcher(
            config.token,
            config.aes_key,
            config.corp_id
        )
    
    handler = WeComCallbackHandler(
        config.token,
        config.aes_key,
        config.corp_id,
        dispatcher
    )
    
    bp = Blueprint(name, __name__, url_prefix=url_prefix)
    
    @bp.route("/callback", methods=["GET", "POST"])
    def callback():
        msg_signature = request.args.get("msg_signature", "")
        timestamp = request.args.get("timestamp", "")
        nonce = request.args.get("nonce", "")
        
        if request.method == "GET":
            echostr = request.args.get("echostr", "")
            
            if not all([msg_signature, timestamp, nonce, echostr]):
                logger.warning("Missing required parameters for verification")
                return Response("Missing parameters", status=400)
            
            response_text, status_code = handler.handle_verification(
                msg_signature, timestamp, nonce, echostr
            )
            return Response(response_text, status=status_code, content_type="text/plain")
        
        elif request.method == "POST":
            if not all([msg_signature, timestamp, nonce]):
                logger.warning("Missing required parameters for message")
                return Response("Missing parameters", status=400)
            
            post_data = request.get_data(as_text=True)
            
            if not post_data:
                logger.warning("Empty POST body")
                return Response("Empty body", status=400)
            
            response_text, status_code = handler.handle_message(
                msg_signature, timestamp, nonce, post_data
            )
            return Response(
                response_text,
                status=status_code,
                content_type="application/xml; charset=utf-8"
            )
    
    return bp


def create_wecom_view(
    config: Optional[WeComConfig] = None,
    dispatcher: Optional[MessageDispatcher] = None
):
    if config is None:
        config = WeComConfig()
    
    if dispatcher is None:
        dispatcher = MessageDispatcher(
            config.token,
            config.aes_key,
            config.corp_id
        )
    
    handler = WeComCallbackHandler(
        config.token,
        config.aes_key,
        config.corp_id,
        dispatcher
    )
    
    def wecom_callback_view():
        msg_signature = request.args.get("msg_signature", "")
        timestamp = request.args.get("timestamp", "")
        nonce = request.args.get("nonce", "")
        
        if request.method == "GET":
            echostr = request.args.get("echostr", "")
            
            if not all([msg_signature, timestamp, nonce, echostr]):
                logger.warning("Missing required parameters for verification")
                return Response("Missing parameters", status=400)
            
            response_text, status_code = handler.handle_verification(
                msg_signature, timestamp, nonce, echostr
            )
            return Response(response_text, status=status_code, content_type="text/plain")
        
        elif request.method == "POST":
            if not all([msg_signature, timestamp, nonce]):
                logger.warning("Missing required parameters for message")
                return Response("Missing parameters", status=400)
            
            post_data = request.get_data(as_text=True)
            
            if not post_data:
                logger.warning("Empty POST body")
                return Response("Empty body", status=400)
            
            response_text, status_code = handler.handle_message(
                msg_signature, timestamp, nonce, post_data
            )
            return Response(
                response_text,
                status=status_code,
                content_type="application/xml; charset=utf-8"
            )
    
    return wecom_callback_view


__all__ = [
    "create_wecom_blueprint",
    "create_wecom_view",
]

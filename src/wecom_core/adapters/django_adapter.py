from typing import Optional
from django.http import HttpResponse, HttpRequest
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from ..config import WeComConfig
from ..dispatcher import MessageDispatcher
from ..logging_config import get_logger
from . import WeComCallbackHandler

logger = get_logger(__name__)


_global_handler: Optional[WeComCallbackHandler] = None


def setup_wecom_callback(
    config: Optional[WeComConfig] = None,
    dispatcher: Optional[MessageDispatcher] = None
):
    global _global_handler
    
    if config is None:
        config = WeComConfig()
    
    if dispatcher is None:
        dispatcher = MessageDispatcher(
            config.token,
            config.aes_key,
            config.corp_id
        )
    
    _global_handler = WeComCallbackHandler(
        config.token,
        config.aes_key,
        config.corp_id,
        dispatcher
    )
    
    return _global_handler


@csrf_exempt
@require_http_methods(["GET", "POST"])
def wecom_callback_view(request: HttpRequest) -> HttpResponse:
    global _global_handler
    
    if _global_handler is None:
        setup_wecom_callback()
    
    msg_signature = request.GET.get("msg_signature", "")
    timestamp = request.GET.get("timestamp", "")
    nonce = request.GET.get("nonce", "")
    
    if request.method == "GET":
        echostr = request.GET.get("echostr", "")
        
        if not all([msg_signature, timestamp, nonce, echostr]):
            logger.warning("Missing required parameters for verification")
            return HttpResponse("Missing parameters", status=400)
        
        response_text, status_code = _global_handler.handle_verification(
            msg_signature, timestamp, nonce, echostr
        )
        return HttpResponse(
            response_text,
            status=status_code,
            content_type="text/plain"
        )
    
    elif request.method == "POST":
        if not all([msg_signature, timestamp, nonce]):
            logger.warning("Missing required parameters for message")
            return HttpResponse("Missing parameters", status=400)
        
        post_data = request.body.decode("utf-8")
        
        if not post_data:
            logger.warning("Empty POST body")
            return HttpResponse("Empty body", status=400)
        
        response_text, status_code = _global_handler.handle_message(
            msg_signature, timestamp, nonce, post_data
        )
        return HttpResponse(
            response_text,
            status=status_code,
            content_type="application/xml; charset=utf-8"
        )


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
    
    @csrf_exempt
    @require_http_methods(["GET", "POST"])
    def callback_view(request: HttpRequest) -> HttpResponse:
        msg_signature = request.GET.get("msg_signature", "")
        timestamp = request.GET.get("timestamp", "")
        nonce = request.GET.get("nonce", "")
        
        if request.method == "GET":
            echostr = request.GET.get("echostr", "")
            
            if not all([msg_signature, timestamp, nonce, echostr]):
                logger.warning("Missing required parameters for verification")
                return HttpResponse("Missing parameters", status=400)
            
            response_text, status_code = handler.handle_verification(
                msg_signature, timestamp, nonce, echostr
            )
            return HttpResponse(
                response_text,
                status=status_code,
                content_type="text/plain"
            )
        
        elif request.method == "POST":
            if not all([msg_signature, timestamp, nonce]):
                logger.warning("Missing required parameters for message")
                return HttpResponse("Missing parameters", status=400)
            
            post_data = request.body.decode("utf-8")
            
            if not post_data:
                logger.warning("Empty POST body")
                return HttpResponse("Empty body", status=400)
            
            response_text, status_code = handler.handle_message(
                msg_signature, timestamp, nonce, post_data
            )
            return HttpResponse(
                response_text,
                status=status_code,
                content_type="application/xml; charset=utf-8"
            )
    
    return callback_view


__all__ = [
    "wecom_callback_view",
    "setup_wecom_callback",
    "create_wecom_view",
]

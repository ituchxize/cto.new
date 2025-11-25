from typing import Optional
from fastapi import APIRouter, Request, Response, Query
from fastapi.responses import PlainTextResponse
from ..config import WeComConfig
from ..dispatcher import MessageDispatcher
from ..logging_config import get_logger
from . import WeComCallbackHandler

logger = get_logger(__name__)


def create_wecom_router(
    config: Optional[WeComConfig] = None,
    dispatcher: Optional[MessageDispatcher] = None,
    prefix: str = "/wechat",
    tags: Optional[list] = None
) -> APIRouter:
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
    
    if tags is None:
        tags = ["wecom"]
    
    router = APIRouter(prefix=prefix, tags=tags)
    
    @router.get("/callback")
    async def verification_callback(
        msg_signature: str = Query(...),
        timestamp: str = Query(...),
        nonce: str = Query(...),
        echostr: str = Query(...)
    ):
        logger.info("Handling verification request")
        response_text, status_code = handler.handle_verification(
            msg_signature, timestamp, nonce, echostr
        )
        return PlainTextResponse(
            content=response_text,
            status_code=status_code
        )
    
    @router.post("/callback")
    async def message_callback(
        request: Request,
        msg_signature: str = Query(...),
        timestamp: str = Query(...),
        nonce: str = Query(...)
    ):
        logger.info("Handling message request")
        post_data = await request.body()
        post_data_str = post_data.decode("utf-8")
        
        if not post_data_str:
            logger.warning("Empty POST body")
            return Response(
                content="Empty body",
                status_code=400,
                media_type="text/plain"
            )
        
        response_text, status_code = handler.handle_message(
            msg_signature, timestamp, nonce, post_data_str
        )
        return Response(
            content=response_text,
            status_code=status_code,
            media_type="application/xml; charset=utf-8"
        )
    
    return router


__all__ = [
    "create_wecom_router",
]

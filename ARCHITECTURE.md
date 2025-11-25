# Architecture Documentation

## Overview

The WeCom Core library provides a reusable, modular architecture for handling Enterprise WeChat messages. It separates concerns into distinct layers:

1. **Configuration Layer** (`config.py`)
2. **Security Layer** (`verification.py`, `crypto.py`)
3. **Model Layer** (`models.py`)
4. **Dispatcher Layer** (`dispatcher.py`)

## Component Details

### Configuration Layer

**Module:** `wecom_core.config`

Handles loading and validation of WeCom credentials from environment variables or .env files.

**Key Classes:**
- `WeComConfig`: Main configuration class

**Validation:**
- Ensures required fields are present (corp_id, token, aes_key)
- Validates AES key length (must be 43 characters)
- Provides secure repr() that masks sensitive data

### Security Layer

**Modules:** `wecom_core.verification`, `wecom_core.crypto`

Implements WeCom security protocols.

**Verification** (`verification.py`):
- SHA1 signature verification
- Timestamp validation to prevent replay attacks
- Combined request verification

**Encryption** (`crypto.py`):
- AES-CBC encryption/decryption
- PKCS7 padding (32-byte blocks)
- Corp ID validation in encrypted messages
- Support for both encrypted and plaintext messages

**Message Format:**
```
[16-byte nonce][4-byte msg_len][msg_content][corp_id]
```

### Model Layer

**Module:** `wecom_core.models`

Provides typed message models and XML parsing.

**Base Classes:**
- `BaseMessage`: Base for all message types
- Specialized classes: `TextMessage`, `ImageMessage`, `VoiceMessage`, `VideoMessage`, `FileMessage`, `LocationMessage`, `EventMessage`

**Registry System:**
- `MessageRegistry`: Extensible registry for message types
- `register_message_type()`: Function to add custom types
- Default registry supports all standard WeCom message types

**Parsing:**
- XML to Python object conversion
- Automatic type detection and routing
- Support for custom message types

### Dispatcher Layer

**Module:** `wecom_core.dispatcher`

Routes messages to appropriate handlers with middleware support.

**Key Classes:**
- `MessageDispatcher`: Main dispatcher class

**Features:**
- Type-based routing (message type, event type)
- Decorator-based handler registration
- Default handler fallback
- Pre/post processing hooks
- Integrated verification and decryption

**Handler Registration:**
```python
@dispatcher.message_handler("text")
def handle_text(message: TextMessage):
    return "Response"

@dispatcher.event_handler("subscribe")
def handle_subscribe(message: EventMessage):
    return "Welcome"

@dispatcher.default_handler()
def handle_default(message):
    return "Fallback"
```

## Data Flow

```
Incoming Request
    ↓
[Verification] - verify_request()
    ↓
[Decryption] - WXBizMsgCrypt.decrypt() (if encrypted)
    ↓
[Parsing] - parse_xml_message()
    ↓
[Pre-Hooks] - dispatcher._pre_handlers
    ↓
[Handler Routing] - dispatcher.dispatch()
    ↓
[Handler Execution] - user-defined handler
    ↓
[Post-Hooks] - dispatcher._post_handlers
    ↓
Response
```

## Error Handling

**Exception Hierarchy:**
```
WeComError (base)
├── ConfigurationError
├── VerificationError
├── DecryptionError
├── EncryptionError
└── MessageParseError
```

All exceptions inherit from `WeComError` for easy catch-all handling.

## Logging

Module-level loggers are used throughout:
- `get_logger(__name__)` in each module
- Configurable via `setup_logging(level, format_string)`
- Structured log messages with context

**Log Levels:**
- DEBUG: Successful operations, detailed info
- INFO: Key operations (config loaded, handler registered)
- WARNING: Verification failures, missing handlers
- ERROR: Exceptions, decryption failures

## Extensibility Points

1. **Custom Message Types:**
   - Create dataclass inheriting from `BaseMessage`
   - Register with `register_message_type()`

2. **Custom Handlers:**
   - Use `@dispatcher.message_handler()` decorator
   - Implement handler function with message parameter

3. **Middleware:**
   - `dispatcher.add_pre_handler()` - before routing
   - `dispatcher.add_post_handler()` - after handler execution

4. **Custom Verification:**
   - Override `verify_request()` parameters
   - Disable timestamp validation if needed

## Integration Patterns

### Flask Integration
```python
@app.route("/wecom/callback", methods=["POST"])
def callback():
    result = dispatcher.handle_request(
        signature=request.args["msg_signature"],
        timestamp=request.args["timestamp"],
        nonce=request.args["nonce"],
        encrypt_text=request.get_data(as_text=True)
    )
    return result or "success"
```

### FastAPI Integration
```python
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

## Testing Strategy

- **Unit Tests:** Each module has comprehensive unit tests
- **Integration Tests:** `demo.py` serves as integration test
- **Test Coverage:** All major code paths covered
- **Mock Data:** Uses valid WeCom test credentials

## Performance Considerations

- **Crypto Operations:** AES encryption is CPU-bound
- **XML Parsing:** Uses built-in ElementTree (fast, memory-efficient)
- **Handler Lookup:** O(1) dictionary lookup
- **Memory:** Message objects use dataclasses (minimal overhead)

## Security Considerations

- **Signature Verification:** Always verify before processing
- **Timestamp Validation:** Prevents replay attacks (default 5 min window)
- **Corp ID Validation:** Ensures message is for correct corp
- **Credential Storage:** Never log sensitive data (token, aes_key)
- **Exception Messages:** Avoid leaking sensitive info in errors

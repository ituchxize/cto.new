class WeComError(Exception):
    pass


class ConfigurationError(WeComError):
    pass


class VerificationError(WeComError):
    pass


class DecryptionError(WeComError):
    pass


class EncryptionError(WeComError):
    pass


class MessageParseError(WeComError):
    pass

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from wecom_core import WeComConfig
from wecom_core.exceptions import ConfigurationError


def test_config_with_params():
    config = WeComConfig(
        corp_id="test_corp",
        token="test_token",
        aes_key="jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C",
        agent_id="12345",
        load_from_env=False
    )
    
    assert config.corp_id == "test_corp"
    assert config.token == "test_token"
    assert config.aes_key == "jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C"
    assert config.agent_id == "12345"


def test_config_missing_required_field():
    with pytest.raises(ConfigurationError):
        WeComConfig(
            corp_id="test_corp",
            token=None,
            aes_key="jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C",
            load_from_env=False
        )


def test_config_invalid_aes_key_length():
    with pytest.raises(ConfigurationError):
        WeComConfig(
            corp_id="test_corp",
            token="test_token",
            aes_key="short_key",
            load_from_env=False
        )


def test_config_repr():
    config = WeComConfig(
        corp_id="test_corp",
        token="test_token",
        aes_key="jWmYm7qr5nMoAUwZRjGtBxmz3KA1tkAj3ykkR6q2B2C",
        agent_id="12345",
        load_from_env=False
    )
    
    repr_str = repr(config)
    assert "test_corp" in repr_str
    assert "test_token" not in repr_str
    assert "*****" in repr_str

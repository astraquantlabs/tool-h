import pytest
from tool_h.services.dns import classify_address,resolve_hostname

def test_hostname_rejects_url()->None:
    with pytest.raises(ValueError): resolve_hostname("https://example.com/path")

def test_address_classification()->None:
    assert classify_address("127.0.0.1")=="loopback"
    assert classify_address("192.168.1.2")=="private"

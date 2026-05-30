from src.utils.validators import is_valid_http_url


def test_accepts_http_and_https():
    assert is_valid_http_url("https://example.com")
    assert is_valid_http_url("http://example.com/docs")


def test_rejects_invalid_urls():
    assert not is_valid_http_url("ftp://example.com")
    assert not is_valid_http_url("example.com")

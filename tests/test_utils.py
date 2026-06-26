from app.utils import allowed_file, normalize_url


def test_normalize_url_adds_https_when_scheme_is_missing():
    assert normalize_url("example.com") == "https://example.com"


def test_normalize_url_keeps_existing_scheme():
    assert normalize_url("http://example.com") == "http://example.com"
    assert normalize_url("https://example.com") == "https://example.com"


def test_allowed_file_accepts_only_supported_extensions():
    assert allowed_file("logo.PNG")
    assert allowed_file("avatar.webp")
    assert not allowed_file("notes.txt")
    assert not allowed_file("filename-without-extension")

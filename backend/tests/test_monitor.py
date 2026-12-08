import pytest

from app.monitor import validate_url, check_website


def test_validate_https_url():
    # Проверка разрешённого HTTPS-адреса
    validate_url("https://example.com")


def test_reject_localhost():
    # Локальные адреса должны блокироваться
    with pytest.raises(ValueError):
        validate_url("http://localhost")


def test_reject_private_ip():
    # Частные IP-адреса должны блокироваться
    with pytest.raises(ValueError):
        validate_url("http://192.168.1.1")


def test_reject_invalid_protocol():
    # FTP не должен разрешаться
    with pytest.raises(ValueError):
        validate_url("ftp://example.com")


def test_reject_unknown_domain():
    # Несуществующий домен должен приводить к ошибке
    with pytest.raises(ValueError):
        validate_url(
            "https://this-domain-should-not-exist-123456789.com"
        )


@pytest.mark.anyio
async def test_check_website_invalid_url():
    # Проверка обработки запрещённого адреса
    result = await check_website("http://localhost")

    assert result["is_available"] is False
    assert result["status_code"] is None
    assert result["error_message"] is not None
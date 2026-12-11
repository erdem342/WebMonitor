

import pytest
from unittest.mock import patch, AsyncMock


from app.monitor import validate_url, check_website


def test_validate_https_url():
    """Разрешённый HTTPS-адрес."""
    validate_url("https://example.com")


def test_reject_localhost():
    """Запрет localhost."""
    with pytest.raises(ValueError):
        validate_url("http://localhost")


def test_reject_private_ip():
    """Запрет частных IPv4-адресов."""
    with pytest.raises(ValueError):
        validate_url("http://192.168.1.1")


def test_reject_invalid_protocol():
    """Запрет FTP."""
    with pytest.raises(ValueError):
        validate_url("ftp://example.com")


def test_reject_unknown_domain():
    """Запрет домена, который не удаётся разрешить."""
    with pytest.raises(ValueError):
        validate_url(
            "https://this-domain-should-not-exist-123456789.com"
        )


def test_reject_custom_port():
    """Запрет нестандартных портов."""
    with pytest.raises(ValueError):
        validate_url("https://example.com:8080")


def test_reject_url_credentials():
    """Запрет логина и пароля в URL."""
    with pytest.raises(ValueError):
        validate_url("https://user:password@example.com")


def test_reject_ipv6_loopback():
    """Запрет IPv6 loopback."""
    with pytest.raises(ValueError):
        validate_url("http://[::1]")


def test_reject_ipv4_mapped_ipv6():
    """Запрет IPv4-mapped IPv6 с частным IPv4."""
    with pytest.raises(ValueError):
        validate_url("http://[::ffff:192.168.1.1]")


@pytest.mark.anyio
async def test_check_website_invalid_url():
    """Запрещённый URL не должен проверяться."""
    result = await check_website("http://localhost")

    assert result["is_available"] is False
    assert result["status_code"] is None
    assert result["error_message"] is not None


@pytest.mark.anyio
async def test_check_website_does_not_follow_redirects():
    """HTTP-клиент не должен следовать перенаправлениям."""

    mock_response = AsyncMock()
    mock_response.status_code = 302

    with patch("app.monitor.validate_url"), \
         patch("app.monitor.httpx.AsyncClient") as mock_client:

        mock_client.return_value.__aenter__.return_value.get = AsyncMock(
            return_value=mock_response
        )

        result = await check_website("https://example.com")

        assert result["status_code"] == 302
        assert result["is_available"] is False

        mock_client.assert_called_once_with(
            timeout=10.0,
            follow_redirects=False,
            trust_env=False
        )


@pytest.mark.anyio
async def test_check_website_server_error():
    """HTTP 500 должен считаться недоступностью."""

    mock_response = AsyncMock()
    mock_response.status_code = 500

    with patch("app.monitor.validate_url"), \
         patch("app.monitor.httpx.AsyncClient") as mock_client:

        mock_client.return_value.__aenter__.return_value.get = AsyncMock(
            return_value=mock_response
        )

        result = await check_website("https://example.com")

        assert result["status_code"] == 500
        assert result["is_available"] is False


@pytest.mark.anyio
async def test_check_website_timeout():
    """Тайм-аут должен обрабатываться без падения программы."""

    import httpx

    with patch("app.monitor.validate_url"), \
         patch("app.monitor.httpx.AsyncClient") as mock_client:

        mock_client.return_value.__aenter__.return_value.get = AsyncMock(
            side_effect=httpx.TimeoutException("Request timeout")
        )

        result = await check_website("https://example.com")

        assert result["is_available"] is False
        assert result["status_code"] is None
        assert result["error_message"] is not None


@pytest.mark.anyio
async def test_check_website_connection_error():
    """Ошибка соединения должна корректно обрабатываться."""

    import httpx

    with patch("app.monitor.validate_url"), \
         patch("app.monitor.httpx.AsyncClient") as mock_client:

        mock_client.return_value.__aenter__.return_value.get = AsyncMock(
            side_effect=httpx.ConnectError("Connection failed")
        )

        result = await check_website("https://example.com")

        assert result["is_available"] is False
        assert result["status_code"] is None
        assert result["error_message"] is not None
import ipaddress
import socket
import time
from urllib.parse import urlparse

import httpx


def validate_url(url: str):
    """Проверяет URL и запрещает обращение к внутренним адресам."""

    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            raise ValueError("Разрешены только HTTP и HTTPS")

        if not parsed.hostname:
            raise ValueError("Некорректный адрес сайта")

        if parsed.username or parsed.password:
            raise ValueError("Авторизация в URL запрещена")

        hostname = parsed.hostname.lower()

        if hostname == "localhost" or hostname.endswith(".localhost"):
            raise ValueError("Локальные адреса запрещены")

        port = parsed.port or (443 if parsed.scheme == "https" else 80)

        if port not in (80, 443):
            raise ValueError("Разрешены только порты 80 и 443")

        try:
            addresses = socket.getaddrinfo(
                hostname,
                port,
                type=socket.SOCK_STREAM
            )
        except socket.gaierror:
            raise ValueError("Не удалось определить IP-адрес сайта")

        if not addresses:
            raise ValueError("IP-адрес сайта не найден")

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
                ip = ip.ipv4_mapped

            if not ip.is_global:
                raise ValueError(
                    "Доступ к локальным и внутренним IP запрещён"
                )

    except ValueError:
        raise
    except Exception:
        raise ValueError("Некорректный URL")


async def check_website(url: str):
    """Проверяет доступность сайта."""

    try:
        validate_url(url)

        start_time = time.perf_counter()

        async with httpx.AsyncClient(
            timeout=10.0,
            follow_redirects=False,
            trust_env=False
        ) as client:

            response = await client.get(url)

        response_time = (time.perf_counter() - start_time) * 1000

        return {
            "status_code": response.status_code,
            "response_time": round(response_time, 2),
            "is_available": 200 <= response.status_code < 300,
            "error_message": None
        }

    except Exception as error:
        return {
            "status_code": None,
            "response_time": None,
            "is_available": False,
            "error_message": str(error)[:1000]
        }
import asyncio
import ipaddress
import socket
import time

import httpx
from urllib.parse import urlparse


def validate_url(url: str):
    """Проверка URL и защита от обращения к внутренним адресам."""

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Разрешены только HTTP и HTTPS")

    if not parsed.hostname:
        raise ValueError("Некорректный адрес сайта")

    hostname = parsed.hostname.lower()

    if hostname == "localhost" or hostname.endswith(".localhost"):
        raise ValueError("Локальные адреса запрещены")

    try:
        addresses = socket.getaddrinfo(
            hostname,
            parsed.port or (443 if parsed.scheme == "https" else 80),
            type=socket.SOCK_STREAM
        )
    except socket.gaierror:
        raise ValueError("Не удалось определить IP-адрес сайта")

    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])

        if not ip.is_global:
            raise ValueError("Доступ к локальным и внутренним IP запрещён")


async def check_website(url: str):
    """Проверка доступности сайта."""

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
            "is_available": 200 <= response.status_code < 400,
            "error_message": None
        }

    except Exception as error:
        return {
            "status_code": None,
            "response_time": None,
            "is_available": False,
            "error_message": str(error)[:1000]
        }
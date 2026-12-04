"""Library-independent HTTP contracts. Callers own injected sessions and pools."""

from __future__ import annotations

import asyncio
import http.client
from collections.abc import Awaitable, Callable, Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any, Literal, Protocol, TypedDict
from urllib.parse import urlsplit

MAX_BYTES = 15 * 1024 * 1024


@dataclass
class Request:
    method: str
    url: str = field(repr=False)
    headers: dict[str, str] = field(repr=False)
    content: bytes | None = field(default=None, repr=False)
    timeout: float = 20


@dataclass
class Response:
    status_code: int
    content: bytes = field(default=b"", repr=False)
    headers: Mapping[str, str] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        if len(self.content) > MAX_BYTES:
            raise ValueError("Response exceeds 15 MiB")
        self.headers = {key.lower(): value for key, value in self.headers.items()}


class Sender(Protocol):
    def __call__(self, request: Request, /) -> Response: ...


class AsyncSender(Protocol):
    def __call__(self, request: Request, /) -> Awaitable[Response]: ...


Middleware = Callable[[Sender], Sender]
AsyncMiddleware = Callable[[AsyncSender], AsyncSender]


class LogEntry(TypedDict):
    method: str
    status: int | None
    duration_ms: float
    level: Literal["info", "warning", "error"]


Logger = Callable[[LogEntry], None]
AsyncLogger = Callable[[LogEntry], Awaitable[None]]


def _append(buf: bytearray, chunk: bytes) -> None:
    if len(buf) + len(chunk) > MAX_BYTES:
        raise ValueError("Response exceeds 15 MiB")
    buf.extend(chunk)


def _read(chunks: Iterable[bytes]) -> bytes:
    buf = bytearray()
    for chunk in chunks:
        _append(buf, chunk)
    return bytes(buf)


def stdlib_transport(request: Request) -> Response:
    """One HTTPS connection per request. Redirects are returned to the SDK."""
    url = urlsplit(request.url)
    if url.scheme != "https" or not url.hostname:
        raise ValueError("HTTPS required")
    conn = http.client.HTTPSConnection(url.hostname, url.port, timeout=request.timeout)
    try:
        conn.request(
            request.method,
            url.path + ("?" + url.query if url.query else ""),
            body=request.content,
            headers=request.headers,
        )
        with conn.getresponse() as res:
            return Response(res.status, res.read(MAX_BYTES + 1), dict(res.getheaders()))
    finally:
        conn.close()


async def async_stdlib_transport(request: Request) -> Response:
    return await asyncio.to_thread(stdlib_transport, request)


def httpx_transport(client: Any) -> Sender:
    """Borrow an httpx.Client and preserve its pool, configuration and hooks."""

    def send(r: Request) -> Response:
        with client.stream(
            r.method,
            r.url,
            headers=r.headers,
            content=r.content,
            timeout=r.timeout,
            follow_redirects=False,
        ) as res:
            return Response(res.status_code, _read(res.iter_bytes()), res.headers)

    return send


def async_httpx_transport(client: Any) -> AsyncSender:
    async def send(r: Request) -> Response:
        async with client.stream(
            r.method,
            r.url,
            headers=r.headers,
            content=r.content,
            timeout=r.timeout,
            follow_redirects=False,
        ) as res:
            buf = bytearray()
            async for chunk in res.aiter_bytes():
                _append(buf, chunk)
            return Response(res.status_code, bytes(buf), res.headers)

    return send


def requests_transport(session: Any) -> Sender:
    """Borrow a requests.Session."""

    def send(r: Request) -> Response:
        with session.request(
            r.method,
            r.url,
            headers=r.headers,
            data=r.content,
            timeout=r.timeout,
            allow_redirects=False,
            stream=True,
        ) as res:
            return Response(
                res.status_code, _read(res.iter_content(65536)), res.headers
            )

    return send


def aiohttp_transport(session: Any) -> AsyncSender:
    """Borrow an aiohttp.ClientSession."""

    async def send(r: Request) -> Response:
        from importlib import import_module

        URL = import_module("yarl").URL
        async with session.request(
            r.method,
            URL(r.url, encoded=True),
            headers=r.headers,
            data=r.content,
            timeout=r.timeout,
            allow_redirects=False,
            raise_for_status=False,
        ) as res:
            buf = bytearray()
            async for chunk in res.content.iter_chunked(65536):
                _append(buf, chunk)
            return Response(res.status, bytes(buf), res.headers)

    return send


def logging_logger(logger: Any) -> Logger:
    def log(entry: LogEntry) -> None:
        getattr(logger, entry["level"])("Pereval HTTP", extra={"pereval": entry})

    return log


def structlog_logger(logger: Any) -> Logger:
    def log(entry: LogEntry) -> None:
        getattr(logger, entry["level"])(
            "Pereval HTTP", **{k: v for k, v in entry.items() if k != "level"}
        )

    return log


def loguru_logger(logger: Any) -> Logger:
    def log(entry: LogEntry) -> None:
        getattr(logger.bind(**entry), entry["level"])("Pereval HTTP")

    return log

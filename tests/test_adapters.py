import logging
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import aiohttp
import httpx
import requests
import structlog
from loguru import logger

from pereval import (
    ApiError,
    AsyncClient,
    Client,
    Request,
    Response,
    aiohttp_transport,
    async_httpx_transport,
    httpx_transport,
    logging_logger,
    loguru_logger,
    requests_transport,
    structlog_logger,
)


class Echo(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        data = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        self.send_response(302 if self.path == "/redirect" else 422)
        self.send_header("Location", "/other")
        self.send_header("Content-Type", "application/octet-stream")
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST


class Tests(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Echo)
        cls.base = "http://127.0.0.1:" + str(cls.server.server_port)
        cls.worker = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.worker.join()

    def req(self, path):
        return Request("POST", self.base + path, {}, "Привет".encode())

    def test_sync(self):
        with httpx.Client(follow_redirects=True) as hx, requests.Session() as rs:
            for adapter in [httpx_transport(hx), requests_transport(rs)]:

                def send(r):
                    r.url = self.base + "/echo"
                    return adapter(r)

                with Client("test", transport=send) as c:
                    with self.assertRaises(ApiError) as cm:
                        c.capabilities.get()
                    self.assertEqual(cm.exception.status, 422)
                self.assertEqual(adapter(self.req("/redirect")).status_code, 302)
                self.assertEqual(adapter(self.req("/echo")).content, "Привет".encode())
            self.assertFalse(hx.is_closed)

    async def test_async(self):
        async with (
            httpx.AsyncClient(follow_redirects=True) as hx,
            aiohttp.ClientSession(raise_for_status=True) as session,
        ):
            for adapter in [async_httpx_transport(hx), aiohttp_transport(session)]:

                async def send(r):
                    r.url = self.base + "/echo"
                    r.content = b"{}"
                    return await adapter(r)

                async with AsyncClient("test", transport=send) as c:
                    with self.assertRaises(ApiError) as cm:
                        await c.capabilities.get()
                    self.assertEqual(cm.exception.status, 422)
                self.assertEqual(
                    (await adapter(self.req("/redirect"))).status_code, 302
                )
                self.assertEqual(
                    (await adapter(self.req("/echo"))).content, "Привет".encode()
                )
            self.assertFalse(hx.is_closed or session.closed)

    async def test_async_logger(self):
        trace = []

        async def log(entry):
            trace.append(entry["level"])
            raise RuntimeError()

        async def send(r):
            trace.append("send")
            return Response(200, b"{}")

        def layer(name):
            def wrap(next):
                async def call(r):
                    trace.append(name)
                    result = await next(r)
                    trace.append("/" + name)
                    return result

                return call

            return wrap

        async with AsyncClient(
            "test", transport=send, middleware=[layer("a"), layer("b")], logger=log
        ) as c:
            self.assertEqual(await c.capabilities.get(), {})
        self.assertEqual(trace, ["a", "b", "send", "/b", "/a", "info"])

    def test_loggers(self):
        def run(log):
            for status in (200, 422, 503):
                with Client(
                    "secret", logger=log, transport=lambda r: Response(status, b"{}")
                ) as c:
                    try:
                        c.feed.list("member-id")
                    except ApiError:
                        pass

        with self.assertLogs("pereval-test", level="INFO") as logs:
            run(logging_logger(logging.getLogger("pereval-test")))
        self.assertEqual(
            [r.levelname for r in logs.records], ["INFO", "WARNING", "ERROR"]
        )
        from structlog.testing import capture_logs

        with capture_logs() as entries:
            run(structlog_logger(structlog.get_logger()))
        self.assertEqual(
            [e["log_level"] for e in entries], ["info", "warning", "error"]
        )
        self.assertNotIn("secret", str(entries))
        self.assertNotIn("member-id", str(entries))
        seen = []
        sink = logger.add(lambda m: seen.append(m.record["level"].name))
        try:
            run(loguru_logger(logger))
        finally:
            logger.remove(sink)
        self.assertEqual(seen, ["INFO", "WARNING", "ERROR"])

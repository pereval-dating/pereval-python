import hmac
import json
import unittest
from pathlib import Path

import httpx

from pereval import ApiError, AsyncClient, Client, RpcError, Webhooks


def fixture(name):
    return json.loads(Path(__file__).with_name(name + ".json").read_text())


class Tests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.seen = set()

    def handler(self, r):
        path = r.url.path
        self.seen.add(r.method + " " + path)
        probe = path in ("/healthz", "/readyz")
        self.assertEqual(
            r.headers.get("authorization"),
            None
            if probe or path == "/mcp/demo" or path.startswith("/v2/media/video/")
            else "Bearer mcp-test" if path == "/mcp" else "Bearer partner",
        )
        self.assertEqual(
            r.headers.get("x-commerce-key"),
            "shop"
            if path
            in (
                "/v2/commerce/orders",
                "/v2/commerce/superlikes",
                "/v2/commerce/superlikes/resolve",
            )
            else None,
        )
        if path == "/v2/commerce/superlikes":
            return httpx.Response(200, json={"matched": False})
        if path == "/v2/commerce/superlikes/resolve":
            return httpx.Response(200, json={"status": "cancelled"})
        if probe:
            return httpx.Response(200, content=b"ok")
        if path.startswith("/v2/media/video/"):
            self.assertEqual(
                r.headers.get("range"), None if r.method == "HEAD" else "bytes=2-5"
            )
            return httpx.Response(
                200 if r.method == "HEAD" else 206,
                content=b"" if r.method == "HEAD" else b"clip",
                headers={"Content-Type": "video/mp4"},
            )
        if "/messages/id/" in path and r.method == "GET":
            mime = {
                "photo": "image/jpeg",
                "voice": "audio/mp4",
                "video-note": "video/mp4",
            }[path.rsplit("/", 1)[1]]
            self.assertEqual(r.url.params["as"], "me")
            return httpx.Response(200, content=b"media", headers={"Content-Type": mime})
        if path.endswith("/messages/id/like"):
            self.assertEqual(json.loads(r.content), {"as": "me", "liked": False})
            return httpx.Response(204)
        if "/photos/" in path:
            return httpx.Response(
                200, content=b"image", headers={"Content-Type": "image/jpeg"}
            )
        return httpx.Response(
            200,
            json={"jsonrpc": "2.0", "id": 1, "result": {}}
            if path in ("/mcp", "/mcp/demo")
            else {},
        )

    def test_sync(self):
        with Client(
            "partner", commerce_key="shop", mcp_key="mcp-test", transport=httpx.MockTransport(self.handler)
        ) as c:
            for g, m, args in fixture("calls"):
                getattr(getattr(c, g), m)(*args)
        self.assertEqual(sorted(self.seen), fixture("routes"))

    async def test_async(self):
        async with AsyncClient(
            "partner", commerce_key="shop", mcp_key="mcp-test", transport=httpx.MockTransport(self.handler)
        ) as c:
            for g, m, args in fixture("calls"):
                await getattr(getattr(c, g), m)(*args)
        self.assertEqual(sorted(self.seen), fixture("routes"))

    def test_wire(self):
        requests = []
        logs = []

        def layer(send):
            def run(r):
                requests.append(r)
                return send(r)

            return run

        with Client(
            "partner",
            middleware=[layer],
            logger=logs.append,
            transport=httpx.MockTransport(self.handler),
        ) as c:
            c.feed.list("a/b", {"limit": 3, "hidden": False, "skip": None}, "feed1")
            c.likes.withdraw("me", "peer", "action1")
            c.messages.mark_read("match", "me", "msg")
        self.assertEqual(
            str(requests[0].url),
            "https://api.pereval.dating/v2/members/a%2Fb/feed?limit=3&hidden=false",
        )
        self.assertEqual(requests[0].headers["X-Feed-Request-Ref"], "feed1")
        self.assertEqual(requests[1].headers["X-Action-Ref"], "action1")
        self.assertEqual(requests[1].url.split("?")[1], "from=me")
        self.assertEqual(json.loads(requests[2].content), {"as": "me", "up_to": "msg"})
        self.assertEqual(set(logs[0]), {"method", "status", "duration_ms", "level"})

    def test_failures(self):
        calls = []

        def fail(r):
            calls.append(r)
            return httpx.Response(422, json={"error": "invalid", "message": "detail"})

        with Client("partner", transport=httpx.MockTransport(fail)) as c:
            with self.assertRaises(ValueError):
                c.commerce.order("q", "r")
            with self.assertRaises(ValueError):
                c.feed.list("..")
            with self.assertRaises(ApiError) as e:
                c.likes.dislike("a", "b")
            self.assertEqual(
                (e.exception.status, e.exception.code, e.exception.detail),
                (422, "invalid", "detail"),
            )
            self.assertEqual(len(calls), 1)
        with self.assertRaises(ValueError):
            Client("partner", origin="http://example.org")
        with Client(
            mcp_key="mcp-test",
            transport=httpx.MockTransport(
                lambda r: httpx.Response(
                    200, json={"error": {"code": -1, "message": "bad"}}
                )
            ),
        ) as c:
            with self.assertRaises(RpcError):
                c.mcp.call("method")

    async def test_async_dedicated_mcp_key(self):
        requests = []

        def send(request):
            requests.append((request.url.path, request.headers.get("authorization")))
            return httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": {}})

        async with AsyncClient(mcp_key="agent", transport=httpx.MockTransport(send)) as agent:
            await agent.mcp.call("tools/list")
            await agent.mcp.demo("tools/list")
            with self.assertRaisesRegex(ValueError, "Missing API key"):
                await agent.capabilities.get()
        async with AsyncClient("rest", transport=httpx.MockTransport(send)) as client:
            with self.assertRaisesRegex(ValueError, "Missing MCP key"):
                await client.mcp.call("tools/list")
        self.assertEqual(requests, [("/mcp", "Bearer agent"), ("/mcp/demo", None)])

    def test_rejected_mcp_call_is_not_retried_with_rest_key(self):
        keys = []

        def send(request):
            keys.append(request.headers.get("authorization"))
            return httpx.Response(401, json={"error": "unauthorized"})

        with Client("rest", mcp_key="agent", transport=httpx.MockTransport(send)) as client:
            with self.assertRaises(ApiError) as failure:
                client.mcp.call("tools/list")
            self.assertEqual(failure.exception.status, 401)
        self.assertEqual(keys, ["Bearer agent"])

    def test_no_credential_fallback(self):
        transport = httpx.MockTransport(lambda r: self.fail("unexpected request"))
        with Client("rest", transport=transport) as client:
            with self.assertRaisesRegex(ValueError, "Missing MCP key"):
                client.mcp.call("tools/list")
        with Client(mcp_key="agent", transport=transport) as client:
            with self.assertRaisesRegex(ValueError, "Missing API key"):
                client.capabilities.get()

    def test_webhooks(self):
        hooks = Webhooks("test")

        def sign(data):
            return "sha256=" + hmac.digest(b"test", data, "sha256").hex()

        event = {
            "type": "like",
            "id": "id",
            "created_at": "2026-01-01T00:00:00Z",
            "data": {},
        }
        data = json.dumps(event).encode()
        self.assertEqual(hooks.parse(data, sign(data)), event)
        self.assertFalse(hooks.verify(data, sign(b"other")))
        with self.assertRaises(ValueError):
            hooks.parse(b"{}", sign(b"{}"))

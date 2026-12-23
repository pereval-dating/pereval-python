import inspect
import json
import unittest

import httpx

from pereval import AsyncClient, Client


class PlatformTests(unittest.IsolatedAsyncioTestCase):
    async def test_platform(self):
        def handle(r):
            seen.append(
                (
                    r.method,
                    str(r.url.raw_path, "ascii"),
                    json.loads(r.content) if r.content else None,
                )
            )
            return httpx.Response(200, json={})

        for cls in (Client, AsyncClient):
            seen = []
            c = cls("test", transport=httpx.MockTransport(handle))

            async def call(method, *args):
                v = method(*args)
                return await v if inspect.isawaitable(v) else v

            try:
                await call(c.members.patch, 0, {"height_cm": None})
                await call(c.moderation.context, "q", "i", "verify")
                await call(c.messages.mark_read_with_sharing, "m", "001", "msg", False)
                await call(c.messages.remove, "m", "msg", "001")
                self.assertEqual(
                    seen,
                    [
                        ("PATCH", "/v2/members/0", {"height_cm": None}),
                        (
                            "POST",
                            "/v2/moderation/cases/q/materials/i/context",
                            {"reason": "verify"},
                        ),
                        (
                            "POST",
                            "/v2/matches/m/read",
                            {"local_id": "001", "up_to": "msg", "share": False},
                        ),
                        ("DELETE", "/v2/matches/m/messages/msg?local_id=001", None),
                    ],
                )
            finally:
                if cls is Client:
                    c.close()
                else:
                    await c.aclose()

import json
import unittest

import httpx

from pereval import ApiError, AsyncClient, Client


class PartnerTests(unittest.IsolatedAsyncioTestCase):
    async def test_partner_operations(self):
        def handle(r):
            sent.append(
                (
                    r.method,
                    r.url.raw_path.decode(),
                    json.loads(r.content) if r.content else None,
                    r.headers.get("X-Feed-Request-Ref"),
                )
            )
            if r.method == "PUT":
                return httpx.Response(
                    409, json={"error": "revision_conflict", "message": "stale"}
                )
            return httpx.Response(
                200,
                json={
                    "items": [{"can_like": False, "attributes": []}],
                    "remaining_today": 0,
                },
            )

        for cls in (Client, AsyncClient):
            sent = []
            c = cls("demo", transport=httpx.MockTransport(handle))

            async def call(method, *args):
                result = method(*args)
                return await result if cls is AsyncClient else result

            try:
                await call(c.likes.incoming, "001/a", "user#1")
                await call(c.members.summaries, {"network": False})
                await call(c.attributes.catalogs, "partner")
                data = {
                    "conditions": [
                        {
                            "field": "smoking",
                            "version": 1,
                            "unknown": "exclude",
                            "equals": False,
                        }
                    ],
                    "include_view_only": True,
                }
                page = await call(c.attributes.feed, 0, data, "same-page")
                self.assertIs(page["items"][0]["can_like"], False)
                choice = {
                    "updated_at": "2026-12-28T00:00:00Z",
                    "preferred_genders": ["female", "male"],
                }
                await call(c.members.patch, "001", choice)
                clear = {"revision": 0, "confirm": True, "rules": []}
                with self.assertRaises(ApiError) as error:
                    await call(c.audience.set_partner, clear)
                self.assertEqual(
                    (error.exception.status, error.exception.code),
                    (409, "revision_conflict"),
                )
                self.assertEqual(
                    sent,
                    [
                        ("GET", "/v2/members/001%2Fa/likes/user%231", None, None),
                        ("GET", "/v2/members?network=false", None, None),
                        (
                            "GET",
                            "/v2/integration/attribute-catalogs?partner_id=partner",
                            None,
                            None,
                        ),
                        ("POST", "/v2/members/0/attribute-feed", data, "same-page"),
                        ("PATCH", "/v2/members/001", choice, None),
                        ("PUT", "/v2/integration/audience", clear, None),
                    ],
                )
                await call(c.likes.page, "001", {"count_only": False, "cursor": "a+b"})
                self.assertEqual(
                    sent[-1][1], "/v2/members/001/likes?count_only=false&cursor=a%2Bb"
                )
                await call(c.messages.page, "m", {"local_id": "001", "after": 0})
                self.assertEqual(
                    sent[-1][1], "/v2/matches/m/messages?local_id=001&after=0"
                )
                await call(c.likes.dislike_partial, [{"from": "001", "to": "peer"}])
                self.assertEqual(sent[-1][1], "/v2/dislikes?partial=true")
                self.assertEqual(sent[-1][2]["items"][0]["from"], "001")
            finally:
                if cls is Client:
                    c.close()
                else:
                    await c.aclose()

    async def test_deletion_headers_and_errors(self):
        def handle(r):
            if r.method == "PUT":
                return httpx.Response(
                    409,
                    json={
                        "error": "member_deleted",
                        "deletion_id": "del",
                        "field": "birth_date",
                        "reason": "required",
                        "subject": "sender",
                    },
                )
            if "network_id" in r.url.params:
                return httpx.Response(204, headers={"X-Deletion-Ignored": "true"})
            return httpx.Response(204, headers={"X-Deletion-ID": "del"})

        for cls in (Client, AsyncClient):
            c = cls("demo", transport=httpx.MockTransport(handle))

            async def call(method, *args):
                result = method(*args)
                return await result if cls is AsyncClient else result

            try:
                self.assertEqual(
                    await call(
                        c.members.remove_with_options,
                        "001",
                        {"reason": "account_deleted", "network_id": "n"},
                    ),
                    {"ignored": True},
                )
                self.assertEqual(
                    await call(c.members.remove, "001", "account_deleted"),
                    {"deletion_id": "del"},
                )
                with self.assertRaises(ApiError) as err:
                    await call(c.members.upsert, "001", {})
                e = err.exception
                self.assertEqual(
                    (e.deletion_id, e.reason, e.field, e.subject),
                    ("del", "required", "birth_date", "sender"),
                )
            finally:
                if cls is Client:
                    c.close()
                else:
                    await c.aclose()

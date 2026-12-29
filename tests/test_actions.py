import json
import unittest

import httpx

from pereval import ApiError, AsyncClient, Client

NETWORK = "a94699f7-d3fb-420c-924a-cda0529a3052"
LIKE = {
    "local_id": "a",
    "network_id": NETWORK,
    "super": True,
    "message": "Hi",
    "require_message_visibility": "after_match",
}


class ActionTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.calls = []
        self.status = 200
        self.response = {}

        def handle(r):
            self.calls.append(r)
            return httpx.Response(self.status, json=self.response)

        self.transport = httpx.MockTransport(handle)

    def test_world_and_actions(self):
        with Client("partner", transport=self.transport) as c:
            filters = {"scope": "world", "countries": ["DE", "FR"], "intent": ""}
            self.response = {
                "items": [
                    {
                        "actions": {
                            "like": {"enabled": False},
                            "superlike": {
                                "enabled": True,
                                "message_visibility": "after_match",
                            },
                        },
                        "intents": ["casual"],
                    }
                ]
            }
            self.assertEqual(c.feed.list("a", filters, "page1"), self.response)
            self.assertEqual(self.calls[0].url.query, b"scope=world&countries=DE%2CFR")
            self.assertEqual(self.calls[0].headers["X-Feed-Request-Ref"], "page1")
            c.attributes.feed("a", filters)
            self.assertEqual(
                json.loads(self.calls[1].content),
                {"scope": "world", "countries": ["DE", "FR"]},
            )
            self.assertIn("intent", filters)
            settings = {
                "superlikes": {
                    "send_enabled": False,
                    "message_visibility": "after_match",
                }
            }
            c.integration.update(settings)
            self.assertEqual(json.loads(self.calls[2].content), settings)
            rule = {
                "rules": [
                    {"mode": "strict", "until": "continuous", "same_country": False}
                ],
                "revision": 0,
                "confirm": True,
            }
            c.audience.set_partner(rule)
            self.assertEqual(json.loads(self.calls[3].content), rule)
            reset = {"network_id": NETWORK, "actions": {}, "revision": 0}
            c.actions.set_member("a", reset)
            self.assertEqual(json.loads(self.calls[4].content), reset)
            for feed in [c.feed.list, c.attributes.feed]:
                with self.assertRaisesRegex(ValueError, "conditions"):
                    feed("a", {"intent": "casual"})
            with self.assertRaises(ValueError):
                c.feed.list("a", {"countries": []})
            with self.assertRaises(ValueError):
                c.commerce.send_superlike(LIKE, "sl-1")
            self.assertEqual(len(self.calls), 5)

    async def test_paid(self):
        async with AsyncClient(
            "partner", commerce_key="shop", transport=self.transport
        ) as c:
            self.response = {"matched": False}
            await c.likes.create(LIKE)
            self.assertNotIn("X-Commerce-Key", self.calls[0].headers)
            self.assertEqual(
                await c.commerce.send_superlike(LIKE, "sl-1"), self.response
            )
            self.response = {"status": "applied", "matched": True, "match_id": NETWORK}
            self.assertEqual(await c.commerce.resolve_superlike("sl-1"), self.response)
            self.assertEqual(
                [json.loads(r.content) for r in self.calls], [LIKE, LIKE, {}]
            )
            for r in self.calls[1:]:
                self.assertEqual(r.headers["X-Action-Ref"], "sl-1")
                self.assertEqual(r.headers["X-Commerce-Key"], "shop")
            for ref in ["", " x", "x" * 129]:
                with self.assertRaises(ValueError):
                    await c.commerce.resolve_superlike(ref)
            with self.assertRaises(ValueError):
                await c.commerce.send_superlike({**LIKE, "super": False}, "sl-1")
            self.status = 422
            self.response = {"error": "action_unavailable", "subject": "target"}
            with self.assertRaises(ApiError) as err:
                await c.commerce.send_superlike(LIKE, "sl-1")
            self.assertEqual(
                (err.exception.status, err.exception.code, err.exception.subject),
                (422, "action_unavailable", "target"),
            )
            self.assertEqual(len(self.calls), 4)

    def test_uncertain(self):
        with Client("partner", commerce_key="shop", transport=self.transport) as c:
            for body in [
                {},
                {"matched": 0},
                {"matched": True},
                {"matched": True, "match_id": "bad"},
                {"matched": False, "match_id": None},
            ]:
                self.response = body
                with self.assertRaises(ValueError):
                    c.commerce.send_superlike(LIKE, "sl-1")
                self.response = dict(body, status="applied")
                with self.assertRaises(ValueError):
                    c.commerce.resolve_superlike("sl-1")
            for body in [
                {"status": "cancelled", "matched": False},
                {"status": "other"},
                {"matched": False},
            ]:
                self.response = body
                with self.assertRaises(ValueError):
                    c.commerce.resolve_superlike("sl-1")
            self.status = 202
            self.response = {"status": "cancelled"}
            with self.assertRaises(ValueError):
                c.commerce.resolve_superlike("sl-1")

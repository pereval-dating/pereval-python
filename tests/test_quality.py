import hmac
import json
import unittest
from typing import get_args

import httpx

from pereval import ApiError, AsyncClient, Client, Webhooks, models


class QualityTests(unittest.IsolatedAsyncioTestCase):
    async def test_feed_and_likes(self):
        requests = []
        card = {
            "photo_verified": True,
            "verification_source": "pereval",
            "verified_photo_indexes": [0],
        }

        def handle(r):
            requests.append(r)
            return httpx.Response(200, json={"items": [card], "from": card})

        for kind in (Client, AsyncClient):
            client = kind("test", transport=httpx.MockTransport(handle))

            async def call(method, *args, **kwargs):
                value = method(*args, **kwargs)
                return await value if kind is AsyncClient else value

            try:
                for method, args, expected_key in [
                    (client.feed.list, ("a", {"scope": "world"}, "page"), "items"),
                    (
                        client.attributes.feed,
                        ("a", {"scope": "world"}, "page"),
                        "items",
                    ),
                    (client.likes.list, ("a", 3), "items"),
                    (client.likes.page, ("a", {"direction": "incoming"}), "items"),
                    (client.likes.incoming, ("a", "b"), "from"),
                ]:
                    for kwargs, expected in [
                        ({"profile_video_playback": True}, "true"),
                        ({"profile_video_playback": False}, "false"),
                        ({"profile_video_playback": None}, None),
                        ({}, None),
                    ]:
                        response = await call(method, *args, **kwargs)
                        r = requests[-1]
                        self.assertEqual(
                            r.headers.get("X-Profile-Video-Playback"), expected
                        )
                        self.assertEqual(
                            r.headers.get("X-Feed-Request-Ref"),
                            "page" if r.url.path.endswith("feed") else None,
                        )
                        self.assertNotIn("profile_video_playback", str(r.url))
                        self.assertNotIn(b"profile_video_playback", r.content)
                        self.assertEqual(
                            response[expected_key],
                            card if expected_key == "from" else [card],
                        )
                    count = len(requests)
                    for invalid in ("false", 1, 0, [], {}):
                        with self.assertRaises(TypeError):
                            await call(method, *args, profile_video_playback=invalid)
                    self.assertEqual(len(requests), count)
                await call(client.likes.create, {"from": "a", "to": "b"})
                self.assertNotIn("X-Profile-Video-Playback", requests[-1].headers)
            finally:
                if kind is AsyncClient:
                    await client.aclose()
                else:
                    client.close()

    async def test_advice_and_rules(self):
        requests = []
        response = {"mode": "sandbox", "photo_proof": True}
        status = 200

        def handle(r):
            requests.append(r)
            self.assertNotIn("X-Profile-Video-Playback", r.headers)
            return httpx.Response(status, json=response)

        for kind in (Client, AsyncClient):
            c = kind("demo", transport=httpx.MockTransport(handle))

            async def call(method, *args):
                value = method(*args)
                return await value if kind is AsyncClient else value

            try:
                response = {"mode": "sandbox", "photo_proof": True}
                self.assertTrue((await call(c.capabilities.get))["photo_proof"])
                for reason in get_args(models.CoverReason):
                    hint = {
                        "reason": reason,
                        "position": 2,
                        "url": "https://cdn.test/b",
                    }
                    response = {
                        "moderation": "ok",
                        "visible": True,
                        "cover_advice": hint,
                    }
                    self.assertEqual(await call(c.members.status, "a"), response)
                for bad in (
                    None,
                    {},
                    "bad",
                    {**hint, "reason": "other"},
                    {**hint, "position": True},
                    {**hint, "position": 0},
                ):
                    response = {
                        "moderation": "rejected",
                        "reason": "contact_info",
                        "cover_advice": bad,
                    }
                    self.assertEqual(
                        await call(c.members.status, "a"),
                        {"moderation": "rejected", "reason": "contact_info"},
                    )
                rules = [
                    {"mode": "strict", "until": "match", "photo_proof": source}
                    for source in ("pereval", "pereval_cover")
                ]
                response = {"rules": rules, "revision": 4}
                self.assertEqual(await call(c.audience.get_partner), response)
                body = {**response, "confirm": True}
                status = 422
                response = {
                    "error": "invalid",
                    "message": "confirm_photo_proof required",
                }
                with self.assertRaises(ApiError) as err:
                    await call(c.audience.set_partner, body)
                self.assertEqual(err.exception.status, 422)
                self.assertEqual(json.loads(requests[-1].content), body)
                self.assertNotIn("confirm_photo_proof", body)
                status, response = 200, {"revision": 5}
                for replacement in (rules, []):
                    update = {**body, "rules": replacement, "confirm_photo_proof": True}
                    await call(c.audience.set_partner, update)
                    self.assertEqual(json.loads(requests[-1].content), update)
                    update["network_id"] = "id"
                    await call(c.audience.set_member, "a", update)
                    self.assertEqual(json.loads(requests[-1].content), update)
            finally:
                if kind is AsyncClient:
                    await c.aclose()
                else:
                    c.close()

    def test_signed_cover_rejections(self):
        hooks = Webhooks("test")
        self.assertEqual(
            set(get_args(models.CoverReason)),
            {
                "cover_no_face",
                "cover_multiple_faces",
                "cover_too_small",
                "cover_invalid",
            },
        )
        for reason in (
            *get_args(models.CoverReason),
            "photo_unavailable",
            "video_unavailable",
        ):
            data = {"member": "a", "photo": "https://cdn.test/a", "reason": reason}
            body = json.dumps(
                {
                    "id": "event",
                    "type": "member.rejected",
                    "created_at": "2026-01-01T00:00:00Z",
                    "data": data,
                }
            ).encode()
            signature = "sha256=" + hmac.digest(b"test", body, "sha256").hex()
            self.assertEqual(hooks.parse(body, signature)["data"], data)

"""Inspect proof and advice in the sandbox. Reading the feed may use quota."""

import json
import os

from pereval import Client, models


def current_advice(
    status: models.MemberStatus, submitted: list[str]
) -> models.CoverAdvice | None:
    hint = status.get("cover_advice")
    if (
        status["moderation"] == "ok"
        and status["visible"]
        and not status.get("rechecking")
        and hint
        and 1 <= hint["position"] <= len(submitted)
        and submitted[hint["position"] - 1] == hint["url"]
    ):
        return hint
    return None


if __name__ == "__main__":
    with Client(
        os.environ["PEREVAL_API_KEY"], origin=os.environ["PEREVAL_ORIGIN"]
    ) as client:
        caps = client.capabilities.get()
        member_id = os.environ["PEREVAL_LOCAL_ID"]
        if caps["mode"] != "sandbox" or not member_id:
            raise RuntimeError("Expected a sandbox key and local member ID")
        if caps.get("attribute_audience") and caps.get("photo_proof"):
            for rule in client.audience.get_partner()["rules"]:
                if source := rule.get("photo_proof"):
                    print("Current proof requirement", source)
        photos = json.loads(os.getenv("PEREVAL_SUBMITTED_PHOTOS", "[]"))
        if not isinstance(photos, list) or not all(isinstance(p, str) for p in photos):
            raise ValueError("Expected a JSON array of submitted photo URLs")
        if hint := current_advice(client.members.status(member_id), photos):
            print("Owner-only advice for photo", hint["position"], hint["reason"])
        # This client only displays photos. Omit the declaration if unknown.
        page = client.feed.list(member_id, {"limit": 5}, profile_video_playback=False)
        for card in page["items"]:
            first = bool(card["photos"]) and 0 in card.get("verified_photo_indexes", [])
            print(
                "Verified",
                card["photo_verified"],
                "source",
                card.get("verification_source"),
                "first photo matched",
                first,
            )

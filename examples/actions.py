"""Read-only sandbox check. A feed request may use quota."""

import os

from pereval import Client


def disable_sending(client: Client, local_id: str) -> None:
    """Only call after a member chooses to disable sending superlikes."""
    if not client.capabilities.get().get("pair_actions"):
        raise RuntimeError("Missing reaction support")
    current = client.actions.get_member(local_id)
    current["actions"].setdefault("superlikes", {})["send_enabled"] = False
    client.actions.set_member(local_id, current)


if __name__ == "__main__":
    with Client(
        os.environ["PEREVAL_API_KEY"], origin=os.environ["PEREVAL_ORIGIN"]
    ) as c:
        caps = c.capabilities.get()
        if (
            caps["mode"] != "sandbox"
            or not caps.get("world_countries")
            or not caps.get("pair_actions")
        ):
            raise RuntimeError("Expected sandbox, world_countries and pair_actions")
        member_id = os.environ["PEREVAL_LOCAL_ID"]
        print("Settings revision", c.actions.get_member(member_id)["revision"])
        page = c.feed.list(member_id, {"scope": "world", "countries": ["DE", "FR"]})
        for card in page["items"]:
            if actions := card.get("actions"):
                print(
                    "Like",
                    actions["like"]["enabled"],
                    "Superlike",
                    actions["superlike"]["enabled"],
                    "Note visibility",
                    actions["superlike"]["message_visibility"],
                )

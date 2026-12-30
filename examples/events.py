"""Persist by event ID before acknowledging delivery or advancing the cursor."""

from collections.abc import Awaitable, Callable, Mapping

from pereval import AsyncClient

StoreOnce = Callable[[str, Mapping[str, object]], Awaitable[None]]


async def poll(
    client: AsyncClient,
    after: int,
    store_once: StoreOnce,
    save_cursor: Callable[[int], Awaitable[None]],
) -> None:
    page = await client.events.list(after, 100)
    for event in page["items"]:
        await store_once(event["id"], event)
    await save_cursor(page["next_after"])


async def receive(
    client: AsyncClient, raw_body: bytes, signature: str, store_once: StoreOnce
) -> int:
    try:
        event = client.webhooks.parse(raw_body, signature)
    except ValueError:
        return 400
    await store_once(event["id"], event)
    return 204

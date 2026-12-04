"""Persist by event ID before acknowledging delivery or advancing the cursor."""

from pereval import AsyncClient


async def poll(client: AsyncClient, after, store_once, save_cursor):
    page = await client.events.list(after, 100)
    for event in page["items"]:
        await store_once(event["id"], event)
    await save_cursor(page["next_after"])


async def receive(client: AsyncClient, raw_body: bytes, signature: str, store_once):
    try:
        event = client.webhooks.parse(raw_body, signature)
    except ValueError:
        return 400
    await store_once(event["id"], event)
    return 204

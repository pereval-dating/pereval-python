# Pereval SDK for Python

[![Version](https://img.shields.io/pypi/v/pereval-dating)](https://pypi.org/project/pereval-dating/)
[![Tests](https://github.com/pereval-dating/pereval-python/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/pereval-dating/pereval-python/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/pereval-dating/pereval-python/blob/main/LICENSE)
[API documentation](https://pereval.dating/en/docs/) · [API reference](https://pereval.dating/en/docs/reference/)

Server-side client for the Pereval partner API 2.5.0. Keep partner keys on your server. Use separate credentials, event cursors and storage for sandbox and live.

The SDK covers **92 of 93 HTTP operations** in the [API specification](https://pereval.dating/openapi.yaml), including the optional commerce pilot. Use a standard MCP client for the separate [interactive playground](https://pereval.dating/en/docs/agent-kit/#mcp-playground). Check capabilities with your sandbox key before enabling optional features.

## Separate MCP credentials in SDK 2.6.0

[Issue an MCP key](https://pereval.dating/en/docs/agent-kit/#mcp-setup) for the
selected TEST or LIVE connection. Give the agent only `PEREVAL_MCP_KEY` and
pass it as `mcp_key`. Partner calls to `/mcp` now require this key.
Keep the REST key and webhook secret in the application. If you shared a REST
key with an agent, rotate that key in the application and revoke the old one.
The SDK never substitutes one key for the other. The public demo sends neither.

```python
import os
from pereval import Client

with Client(mcp_key=os.environ["PEREVAL_MCP_KEY"]) as agent:
    tools = agent.mcp.call("tools/list")
```

Check `tools/list` for this connection. The default LIVE tools are
`capabilities` and `list_languages`. Diagnostics, aggregate analytics and
platform settings require additional grants. Member data, actions, events and commerce
are available over MCP only in TEST. Keep actual user operations in the
application's REST client. Before a test write, call the `capabilities` tool
and require `structuredContent.mode` to equal `sandbox`. Stop on any error,
including `isError: true` in a successful HTTP response.

## Installation

Use Python 3.10 or newer. Install the package in your virtual environment and import it as `pereval`.

```sh
python -m pip install pereval-dating==2.6.0
```

Set `PEREVAL_API_KEY` to your sandbox key. The [quickstart](examples/quickstart.py) checks the mode without writing data.

```python
import os
from pereval import AsyncClient

async def feed(member_id: str):
    async with AsyncClient(
        os.environ["PEREVAL_API_KEY"],
        webhook_secret=os.environ["PEREVAL_WEBHOOK_SECRET"],
    ) as client:
        caps = await client.capabilities.get()
        if caps["mode"] != "sandbox":
            raise RuntimeError("Expected sandbox mode")
        return await client.feed.list(member_id, {"limit": 10})
```

## API

See [service methods](src/pereval/py_client.py) for arguments and defaults. Groups cover health, capabilities, languages, members, feed, likes, matches, messages, events, moderation, photos, commerce and MCP. JSON fields keep their wire names. Photo downloads return bytes and a content type. Orders and both paid superlike methods require the additional `commerce_key` option.

## Integrating with an existing application

Use `Client` with `with` and `AsyncClient` with `async with`. By default the SDK uses HTTPX when installed. Otherwise it uses the standard library with one HTTPS connection per request and a worker thread for async calls. For pooled connections install `pereval-dating[httpx]`. The timeout defaults to 20 seconds.

| Optional extra | Adapter for an existing instance |
| --- | --- |
| httpx | `httpx_transport(client)` or `async_httpx_transport(client)` |
| requests | `requests_transport(session)` |
| aiohttp | `aiohttp_transport(session)` |
| structlog | `structlog_logger(logger)` |
| loguru | `loguru_logger(logger)` |

```python
import logging
import os
import requests
from pereval import Client, requests_transport, logging_logger

with requests.Session() as session:
    with Client(os.environ["PEREVAL_API_KEY"],
                transport=requests_transport(session),
                logger=logging_logger(logging.getLogger("pereval"))) as client:
        print(client.capabilities.get()["mode"])
```

Implement `Sender` or `AsyncSender` with the SDK's Request and Response types. Honor request.timeout, never follow redirects and bound response reads to 15 MiB. AsyncClient accepts both sync and awaitable loggers. See [custom extensions](examples/extensions.py). Typed responses are described in `pereval.models`.

Applications own sessions and agents passed through adapters. Middleware receives the next sender and returns a sender. The first layer runs first. Log entries contain method, status, duration and level (info, warning or error). Avoid logging URLs, headers and payloads in custom code.

HTTP failures raise `ApiError` with status, code and detail. MCP errors raise `RpcError`. Transport exceptions propagate. There are no automatic retries. Use stable operation references when retrying supported writes. Redirects are disabled and responses are limited to 15 MiB.

## Event delivery

See [polling and webhook handlers](examples/events.py). Pass the original request bytes and the `X-Network-Signature` header to `client.webhooks.parse`. Persist each event once by ID across both delivery channels. Start polling at cursor 0 and save the next cursor only after the whole page succeeds.

## Tests

Install `build`, `ruff`, `mypy` and `.[test]` from the checkout. Run `python -m unittest discover -s tests`, `mypy src`, `ruff check src tests examples` and `python -m build`. Tests use local transports and require no partner credentials.

## Sandbox integration test

Use two dedicated TEST connections with a small feed and no other event readers. Set `PARTNER_A` and `PARTNER_B` to their REST API keys in the environment. This scenario uses REST only. Optionally set `PEREVAL_ORIGIN` to a trusted HTTPS API origin. Run `python tests/sandbox.py` after installing dependencies. The test checks both partners for sandbox mode before writing. It creates two synthetic members, verifies batch updates, discovery, mutual likes, message deduplication, read receipts, event pagination and validation errors, then requests removal of its test members. Test events can still reach configured webhooks. Run this separately from the offline suite.

MIT license.


## New in API 2.5.0

### Profile checks and owner advice

`client.members.status(local_id)` returns optional `cover_advice`. A suggestion can accompany a visible, approved profile. Show it only to its owner after matching both the URL and the **one-based** position against the submitted photos. Exclude videos when counting. An absent, unknown or malformed suggestion needs no action. The same four codes can also occur in an actual `member.rejected` event, whose data can be read as `pereval.models.MemberRejected`. Check the current moderation decision before acting.

| Code | Suggested change |
| --- | --- |
| `cover_no_face` | Choose a visible face. |
| `cover_multiple_faces` | Choose a photo of one person. |
| `cover_too_small` | Try a closer portrait. |
| `cover_invalid` | Replace the file with a valid still photo. |

Read `photo_verified` for the overall mark. If present, `verification_source` identifies an accepted platform claim (`partner`) or a check by Pereval (`pereval`). Treat a missing source as unknown. The legacy `verified_by` field can only say `partner` and cannot reliably identify the source on older servers. For individual selfie matches use `verified_photo_indexes`, **zero-based** in the visible photos. These indexes can exist without an overall mark.

### Audience requirements

Keep current rules unless an operator explicitly requests a change. Check `attribute_audience` and `photo_proof` in capabilities before changing source requirements. Choose a separate rule for each criterion.

| Criterion | Requirement |
| --- | --- |
| `"verified_photo": true` | A current profile mark from either source. |
| `"photo_proof": "pereval"` | A current Pereval mark and at least one visible photo matched by Pereval. |
| `"photo_proof": "pereval_cover"` | A selfie match for the first visible photo, even if the overall check is incomplete. |

Read the current revision, preserve unrelated rules and include both `"confirm": true` and `"confirm_photo_proof": true` when either the existing or replacement rules contain `photo_proof`. This applies to removal as well. The SDK never confirms automatically. An older client can receive HTTP 422 when replacing these rules. On HTTP 409, read the current revision and review the changes again.

For example, `{"mode":"strict","until":"match","photo_proof":"pereval_cover"}` requires the first visible photo to match a selfie. Both sides must satisfy the other side’s rules. New restrictions may withdraw pending likes. This example leaves existing matches open. Longer requirements may pause a conversation when both integrations support pauses. Preserve existing pause settings and check for pending mapping review before saving.

To correct photos alone, use PATCH. A full PUT must include existing videos to keep them. A new file at the same URL can invalidate a prior check. Re-read status while the new review is pending.

### Video playback

Pass `profile_video_playback=True` or `False` by keyword to `feed.list`, `attributes.feed`, `likes.list`, `likes.page` or `likes.incoming`. Both sync and async clients send `X-Profile-Video-Playback` on these requests only. Passing `None` omits it. This declaration is for aggregate comparisons. It grants no upload rights and counts no plays. Omit it when support is unknown.

For TEST MCP calls, provide the boolean `profile_video_playback` in the arguments of `get_feed`, `list_likes` or `get_incoming_like` if known. This is separate from the SDK's HTTP declaration. Check `isError` on the tool result before reading `structuredContent`.

[Run the sandbox example](examples/quality.py) with `PEREVAL_API_KEY`, `PEREVAL_ORIGIN` and `PEREVAL_LOCAL_ID`. Optionally set `PEREVAL_SUBMITTED_PHOTOS` to a JSON array of the current photo URLs in upload order. Reading the feed may consume quota. The example never changes settings or sends a reaction.

## API 2.4.0 features

See the [example](examples/actions.py) for a country search and per-member reaction settings. Check the capabilities of the partner key on every serving replica before enabling new options. Older servers can ignore new fields.

- With `world_countries`, use `scope=world` and `countries` (for example, DE and FR) on either feed. Start with a new cursor when changing or clearing the search. With `audience_geography`, a rule can check the visitor's `countries`, the owner's `member_countries`, or `same_country` (false requires different known countries). Combine separate rules to restrict both sides.
- The legacy feed filter `intent` has been removed. A nonempty value fails locally. Use `conditions` on the attribute feed for search. Profile `intents` remain display badges.
- With `pair_actions`, configure platform defaults via integration updates. Within `likes` and `superlikes`, `enabled` controls receiving and `send_enabled` controls sending. Read `actions.get_member` and replace overrides with `actions.set_member` using the returned network ID and revision. An empty actions object resets overrides. Re-read after a conflict.
- Check `actions.like.enabled` and `actions.superlike.enabled` independently on fresh profiles. Availability does not imply a sufficient balance. Before attaching a note, inspect `message_visibility`. For guaranteed timing send `require_message_visibility` with `before_match` or `after_match`. On 422 `action_unavailable`, refresh the card. Never silently weaken the requirement or change the reaction.

### Server-side paid superlikes

With `commerce_superlikes` and a spending key, use `commerce.send_superlike` with `super: true` and a durable, unique action reference. Reuse it only for the identical request. Never fall back to ordinary likes. For an uncertain result, stop sending and call `commerce.resolve_superlike` with that reference. This finalizes the operation. An absent send becomes permanently cancelled and late delivery is blocked. Settle the reservation once on `applied`, even when `matched` is false. Release it only on confirmed `cancelled`. If resolution fails or the response is invalid, keep the reservation and retry resolution with the same reference. Never resolve a legacy like.

## API 2.3.0 features

Try the [attribute feed example](examples/attributes.py) with a sandbox API origin in `PEREVAL_ORIGIN`, a test key in `PEREVAL_API_KEY` and an existing local member ID in `PEREVAL_LOCAL_ID`. It prints the catalog revision and number of profiles. Requesting a feed may use the sandbox quota.

The base `protocol_version` remains `2.0.0`. Check capabilities per key. A platform without extra fields can keep using the ordinary feed.

- With `gender_preferences`, include `updated_at` when changing `preferred_genders`. Omitting the list on an update preserves the existing choice.
- With `profile_attributes`, publish a catalog before submitting answers. Use `attribute_mappings` for explicitly reviewed conversions and `attribute_search` for search conditions. A display label alone never establishes a match.
- With `attribute_audience`, partner and member restrictions both apply. Conditions on unknown values must use `unknown: "exclude"`. Disable liking for cards with `can_like: false`. Never retry by silently dropping a restriction.
- With `partner_exchange`, both sides must allow exchange. Review the impact before confirming closures. Process `like.withdrawn` and `match.closed` even if your local cache still shows the pair.
- For replacement writes, fetch the revision, edit the complete set and send it back. On HTTP 409, re-read and resolve the conflict. On 503 `not_ready`, wait before retrying. Keep the same `operation_id` for retries of one reaction and retrieve its receipt after a timeout.

Both Client and AsyncClient expose the methods below. Await each call on AsyncClient.

| Client method | HTTP operation |
| --- | --- |
| `attributes.definitions()` | `GET /v2/integration/attribute-definitions` |
| `attributes.catalogs(partner_id)` | `GET /v2/integration/attribute-catalogs` |
| `attributes.get_catalog()` | `GET /v2/integration/attributes` |
| `attributes.set_catalog(input)` | `PUT /v2/integration/attributes` |
| `attributes.get_mappings()` | `GET /v2/integration/attribute-mappings` |
| `attributes.set_mappings(input)` | `PUT /v2/integration/attribute-mappings` |
| `attributes.preview(input)` | `POST /v2/integration/attribute-mappings/preview` |
| `attributes.get_answers(local_id)` | `GET /v2/members/{local_id}/attributes` |
| `attributes.set_answers(local_id, input)` | `PUT /v2/members/{local_id}/attributes` |
| `attributes.feed(local_id, input, request_ref)` | `POST /v2/members/{local_id}/attribute-feed` |
| `audience.get_partner()` | `GET /v2/integration/audience` |
| `audience.set_partner(input)` | `PUT /v2/integration/audience` |
| `audience.get_member(local_id)` | `GET /v2/members/{local_id}/audience` |
| `audience.set_member(local_id, input)` | `PUT /v2/members/{local_id}/audience` |
| `exchange.get()` | `GET /v2/integration/exchange` |
| `exchange.set(input)` | `PUT /v2/integration/exchange` |
| `reactions.submit(input)` | `POST /v2/reaction-operations` |
| `reactions.receipt(id)` | `GET /v2/reaction-operations/{id}` |
| `members.summaries(filters)` | `GET /v2/members` |
| `members.status(local_id)` | `GET /v2/members/{local_id}/status` |
| `members.counters(local_id)` | `GET /v2/members/{local_id}/counters` |
| `likes.incoming(local_id, network_id)` | `GET /v2/members/{local_id}/likes/{network_id}` |
| `matches.get(match_id, local_id)` | `GET /v2/matches/{match_id}` |
| `photos.dispute(id)` | `POST /v2/photo-checks/{id}/dispute` |

Use `likes.page`, `matches.page` and `messages.page` with query parameters to keep the full response, including pagination cursors. Use `members.remove_with_options` for guarded member removal, `likes.withdraw_with_options` and `likes.undo_dislike_with_options` for `include=profile`, `likes.dislike_partial` for per-item results and `photos.browse` for image sizes.

### Guarded deletion and return

Use `members.remove_with_options` with `reason`, `network_id` and `requested_at`. Keep those values stable across retries. The SDK maps the HTTP 204 headers to `ignored: true` if a guard failed, or `deletion_id` if deletion succeeded. Custom transports must preserve response headers. Save the deletion ID. It can also be available on a `member_deleted` error as `ApiError.deletion_id`.

Only send `recreate: true` with that ID after the member has explicitly chosen to register again. A successful upsert with `resume_required: true` still leaves the profile hidden. Check each batch item separately. Use the returned `photo_paths` only for the authorized viewer.

## API 2.0.0

Check the platform’s integration settings with `client.integration.get()` and the viewer’s
directional chat capabilities with `client.matches.capabilities(match_id, viewer)` before enabling attachment controls.
Use `client.messages.send_photo(match_id, input)` to send a chat photo, or the corresponding voice and video-note methods.
Reuse the sender’s `client_message_id` on retries. Message requests accept `reply_to`, and
history includes reaction and attachment metadata.

Profile video HEAD and GET are anonymous. For example, `client.media.head_video(asset)` reads asset headers.
Voice and video downloads accept an optional HTTP byte range. The public MCP demo call
`client.mcp.demo("tools/list")` never sends the partner key.

Download protected profile photos from your backend using the authorized viewer’s external
ID. Derive the photo key from the lowercase hexadecimal SHA-256 digest of the exact URL
in `photos[]`. See [the published OpenAPI contract](https://pereval.dating/openapi.yaml).

# Changelog

## 2.4.0 — 2026-12-29

- Cover all 92 HTTP operations in API 2.4.0, including reading and replacing member reaction settings and sending and resolving paid superlikes.
- Support world searches across selected countries and audience rules for the owner's country and country comparisons.
- Preserve explicit false settings, expose per-card permissions and allow required note visibility. Validate paid receipts and keep spending credentials off ordinary likes.
- Reject the removed nonempty feed filter `intent` before sending. Use attribute feed conditions instead. Profile badges (`intents`) are unchanged.

## 2.3.0 — 2026-12-28

- Cover all 88 HTTP operations in API 2.3.0. Add catalogs, answers, mappings, attribute search, partner and member audience rules, exchange settings and reaction receipts.
- Add member summaries, status and counters, individual incoming likes, match details and photo review requests.
- Support optional gender preferences, feature discovery, page queries, guarded removal, partial passes, image sizes and profile details on undo.
- Add a sandbox example and regression tests for request paths, explicit false values and stale revisions. Existing v2 calls remain available.
- Preserve guarded deletion headers and structured error fields for explicit member recovery.

## 2.0.0

- Use Partner API 2.0.0 and the `/v2/` REST namespace.
- Support local identifiers and updated member, moderation and messaging operations.

## 1.1.0 — 2026-12-14

- Cover all 53 operations in Partner API 1.3.0.
- Add integration settings, directional chat capabilities, chat attachments, replies and message likes, reviewed profile videos and anonymous MCP demo calls.

## 1.0.0 — 2026-12-04

Initial release of the Python SDK for Pereval partner API 1.0.1.

- Grouped services, typed responses, signed webhooks and event polling.
- Sync and async clients, HTTPX, Requests, aiohttp, logging, structlog and Loguru.
- Composable middleware and custom transports. Optional adapters reuse existing connection pools.

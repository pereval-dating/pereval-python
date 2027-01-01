import hmac
import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any, get_args
from urllib.parse import quote, urlencode, urlsplit

from .models import CoverReason
from .transport import Request, Response

Payload = Mapping[str, Any]
Query = Mapping[str, str | int | float | bool | None]
FeedFilters = Mapping[str, str | int | float | bool | None | Sequence[str]]
_SUPERLIKES = "/v2/commerce/superlikes"


def _playback_headers(enabled: bool | None) -> dict[str, str]:
    """Describe support for playing profile videos. None means unknown."""
    if enabled is None:
        return {}
    if not isinstance(enabled, bool):
        raise TypeError("profile_video_playback must be a bool or None")
    return {"X-Profile-Video-Playback": "true" if enabled else "false"}


def _without_intent(data: Payload) -> dict[str, Any]:
    if data.get("intent") not in (None, ""):
        raise ValueError(
            "Feed intent was removed. Use conditions in attributes.feed (attribute-feed)."
        )
    return {k: v for k, v in data.items() if k != "intent"}


def _feed_query(filters: FeedFilters | None) -> Query:
    args = _without_intent(filters or {})
    countries = args.get("countries")
    if countries is not None and not isinstance(countries, str):
        if (
            not isinstance(countries, (list, tuple))
            or not countries
            or any(not isinstance(c, str) or "," in c for c in countries)
        ):
            raise ValueError("Expected a non-empty list of country codes")
        args["countries"] = ",".join(countries)
    return args


def _validate_receipt(value: Payload, resolve: bool) -> None:
    if (
        resolve
        and value.get("status") == "cancelled"
        and "matched" not in value
        and "match_id" not in value
    ):
        return
    if (resolve and value.get("status") != "applied") or (
        not resolve and "status" in value
    ):
        raise ValueError("Invalid superlike receipt status")
    matched = value.get("matched")
    if not isinstance(matched, bool) or matched != ("match_id" in value):
        raise ValueError("Invalid superlike receipt")
    if matched:
        match = value["match_id"]
        if (
            not isinstance(match, str)
            or not re.fullmatch(
                r"[a-fA-F0-9]{8}-(?:[a-fA-F0-9]{4}-){3}[a-fA-F0-9]{12}", match
            )
            or match == "00000000-0000-0000-0000-000000000000"
        ):
            raise ValueError("Invalid superlike match ID")


@dataclass(frozen=True)
class MediaResponse:
    data: bytes
    headers: Mapping[str, str]
    status: int


class ApiError(Exception):
    def __init__(
        self,
        status: int,
        code: str,
        detail: str,
        *,
        field: str | None = None,
        reason: str | None = None,
        subject: str | None = None,
        deletion_id: str | None = None,
    ):
        super().__init__(f"Pereval HTTP {status}")
        self.status, self.code, self.detail = status, code, detail
        self.field, self.reason, self.subject, self.deletion_id = (
            field,
            reason,
            subject,
            deletion_id,
        )


class RpcError(Exception):
    def __init__(self, code: int, detail: str):
        super().__init__(f"Pereval RPC {code}")
        self.code, self.detail = code, detail


@dataclass(frozen=True)
class Photo:
    data: bytes
    content_type: str


class Webhooks:
    def __init__(self, secret: str):
        self._secret = secret.encode()

    def verify(self, body: bytes, signature: str) -> bool:
        if not self._secret.strip() or not re.fullmatch(
            r"sha256=[0-9a-f]{64}", signature
        ):
            return False
        return hmac.compare_digest(
            "sha256=" + hmac.digest(self._secret, body, "sha256").hex(), signature
        )

    def parse(self, body: bytes, signature: str) -> dict[str, Any]:
        if not self.verify(body, signature):
            raise ValueError("Invalid webhook signature")
        event = json.loads(body.decode())
        if (
            not isinstance(event, dict)
            or not isinstance(event.get("data"), dict)
            or not all(
                isinstance(event.get(k), str) and event[k]
                for k in ("id", "type", "created_at")
            )
        ):
            raise ValueError("Invalid event envelope")
        date = event["created_at"]
        if not re.fullmatch(
            r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)", date
        ):
            raise ValueError("Invalid date")
        datetime.fromisoformat(date.replace("Z", "+00:00"))
        return event


def _segment(value: str) -> str:
    if not value or value in (".", ".."):
        raise ValueError("Invalid path segment")
    return quote(value, safe="")


class Protocol:
    def __init__(self, api_key: str, origin: str, commerce_key: str, mcp_key: str):
        u = urlsplit(origin)
        if (
            (not api_key.strip() and not mcp_key.strip())
            or "\n" in mcp_key
            or "\r" in mcp_key
            or "\r" in api_key
            or "\n" in api_key
            or u.scheme != "https"
            or not u.hostname
            or u.username is not None
            or u.query
            or u.fragment
            or u.path not in ("", "/")
        ):
            raise ValueError("Expected an API or MCP key and HTTPS origin")
        self._origin = origin.rstrip("/")
        self._key = api_key
        self._mcp_key = mcp_key
        self._commerce = commerce_key

    def build(
        self,
        method: str,
        path: str,
        body: Payload | None,
        query: Query | None,
        headers: Mapping[str, str | None] | None,
    ) -> Request:
        fields = {"Content-Type": "application/json"}
        if path not in ("/healthz", "/readyz", "/mcp/demo") and not path.startswith(
            "/v2/media/video/"
        ):
            key = self._mcp_key if path == "/mcp" else self._key
            if not key.strip():
                raise ValueError("Missing MCP key" if path == "/mcp" else "Missing API key")
            fields["Authorization"] = "Bearer " + key
        paid = path in (_SUPERLIKES, _SUPERLIKES + "/resolve")
        if paid:
            ref = (headers or {}).get("X-Action-Ref")
            if (
                not isinstance(ref, str)
                or not ref
                or ref.strip() != ref
                or len(ref.encode()) > 128
            ):
                raise ValueError("Invalid superlike action reference")
        if paid or path == "/v2/commerce/orders":
            if not self._commerce.strip():
                raise ValueError("Missing commerce key")
            fields["X-Commerce-Key"] = self._commerce
        fields.update({k: v for k, v in (headers or {}).items() if v is not None})
        params = urlencode(
            [
                (k, str(v).lower() if isinstance(v, bool) else v)
                for k, v in (query or {}).items()
                if v is not None
            ]
        )
        url = self._origin + path + ("?" + params if params else "")
        data = (
            json.dumps(
                dict(body), ensure_ascii=False, allow_nan=False, separators=(",", ":")
            ).encode()
            if body is not None
            else None
        )
        return Request(method, url, fields, data)


def decode(
    path: str,
    res: Response,
    data: bytes,
    method: str = "GET",
    media: tuple[str, ...] = (),
) -> Any:
    if not 200 <= res.status_code < 300:
        try:
            error = json.loads(data)
        except ValueError:
            error = {}
        if not isinstance(error, dict):
            error = {}
        raise ApiError(
            res.status_code,
            str(error.get("error", "")),
            str(error.get("message", "")),
            **{
                name: value
                for name, value in error.items()
                if name in {"field", "reason", "subject", "deletion_id"}
                and isinstance(value, str)
            },
        )
    paid = path in (_SUPERLIKES, _SUPERLIKES + "/resolve")
    if paid and res.status_code != 200:
        raise ValueError("Invalid superlike receipt status")
    if media:
        mime = res.headers.get("content-type", "").split(";", 1)[0].strip().lower()
        if mime not in media or (method != "HEAD" and not data):
            raise ValueError("Invalid media response")
        return MediaResponse(data, res.headers, res.status_code)
    if path in ("/healthz", "/readyz"):
        if data != b"ok":
            raise ValueError("Invalid probe response")
        return {}
    if re.fullmatch("/v2/members/[^/]+/photos/[^/]+/[^/]+", path):
        mime = res.headers.get("content-type", "").split(";")[0].strip().lower()
        if (
            res.status_code != 200
            or not data
            or mime
            not in (
                "image/png",
                "image/jpeg",
                "image/webp",
                "image/gif",
                "image/svg+xml",
            )
        ):
            raise ValueError("Invalid photo")
        return Photo(data, mime)
    if res.status_code == 204 and path != "/mcp":
        if method == "DELETE" and re.fullmatch("/v2/members/[^/]+", path):
            if res.headers.get("x-deletion-ignored") == "true":
                return {"ignored": True}
            if deletion_id := res.headers.get("x-deletion-id"):
                return {"deletion_id": deletion_id}
        return {}
    value = json.loads(data.decode())
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    if method == "GET" and re.fullmatch("/v2/members/[^/]+/status", path):
        # A malformed optional suggestion must not hide a moderation decision.
        hint = value.get("cover_advice")
        if not (
            isinstance(hint, dict)
            and hint.get("reason") in get_args(CoverReason)
            and type(hint.get("position")) is int
            and hint["position"] > 0
            and isinstance(hint.get("url"), str)
            and hint["url"]
        ):
            value.pop("cover_advice", None)
    if path in ("/mcp", "/mcp/demo"):
        if isinstance(value.get("error"), dict):
            raise RpcError(value["error"]["code"], value["error"]["message"])
        if (
            value.get("jsonrpc") != "2.0"
            or value.get("id") != 1
            or "result" not in value
        ):
            raise ValueError("Invalid RPC response")
        return value["result"]
    if paid:
        _validate_receipt(value, path != _SUPERLIKES)
    return value

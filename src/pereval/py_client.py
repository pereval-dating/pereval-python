from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from time import monotonic
from types import TracebackType
from typing import TYPE_CHECKING, Any, cast

if TYPE_CHECKING:
    import httpx
from . import models
from .common import (
    FeedFilters,
    MediaResponse,
    Payload,
    Photo,
    Protocol,
    Query,
    Webhooks,
    _feed_query,
    _playback_headers,
    _segment,
    _without_intent,
    decode,
)
from .transport import (
    LogEntry,
    Logger,
    Middleware,
    Sender,
    httpx_transport,
    stdlib_transport,
)

Request = Callable[..., Any]


class Health:
    def __init__(self, request: Request) -> None:
        self._request = request

    def live(
        self,
    ) -> dict[str, Any]:
        return cast(dict[str, Any], self._request("GET", "/healthz"))

    def ready(
        self,
    ) -> dict[str, Any]:
        return cast(dict[str, Any], self._request("GET", "/readyz"))


class Capabilities:
    def __init__(self, request: Request) -> None:
        self._request = request

    def get(
        self,
    ) -> models.Capabilities:
        return cast(models.Capabilities, self._request("GET", "/v2/capabilities"))


class Languages:
    def __init__(self, request: Request) -> None:
        self._request = request

    def list(
        self,
    ) -> models.LanguageList:
        return cast(models.LanguageList, self._request("GET", "/v2/languages"))


class Attributes:
    def __init__(self, request: Request) -> None:
        self._request = request

    def definitions(self) -> models.AttributeDefinitions:
        """List voluntary versioned definitions for manual bindings."""
        return cast(
            models.AttributeDefinitions,
            self._request("GET", "/v2/integration/attribute-definitions"),
        )

    def catalogs(self, partner_id: str | None = None) -> models.MappingCatalogs:
        """List partners with published fields or fetch a selected catalog."""
        return cast(
            models.MappingCatalogs,
            self._request(
                "GET",
                "/v2/integration/attribute-catalogs",
                query={"partner_id": partner_id},
            ),
        )

    def get_catalog(self) -> models.AttributeCatalog:
        """Read the authenticated platform's profile fields."""
        return cast(
            models.AttributeCatalog, self._request("GET", "/v2/integration/attributes")
        )

    def set_catalog(self, input: models.AttributeCatalog) -> models.AttributeCatalog:
        """Replace the authenticated platform's profile fields."""
        return cast(
            models.AttributeCatalog,
            self._request("PUT", "/v2/integration/attributes", body=input),
        )

    def get_mappings(self) -> models.MappingSettings:
        """Read your mapping settings and warnings."""
        return cast(
            models.MappingSettings,
            self._request("GET", "/v2/integration/attribute-mappings"),
        )

    def set_mappings(self, input: models.MappingConfig) -> models.MappingSettings:
        """Replace published fields, common bindings and private rules."""
        return cast(
            models.MappingSettings,
            self._request("PUT", "/v2/integration/attribute-mappings", body=input),
        )

    def preview(self, input: models.MappingPreview) -> models.MappingResult:
        """Test one condition against an invented answer."""
        return cast(
            models.MappingResult,
            self._request(
                "POST", "/v2/integration/attribute-mappings/preview", body=input
            ),
        )

    def get_answers(self, local_id: str | int) -> models.AttributeAnswers:
        """Read your own member's approved display answers and revision."""
        return cast(
            models.AttributeAnswers,
            self._request("GET", f"/v2/members/{_segment(str(local_id))}/attributes"),
        )

    def set_answers(
        self, local_id: str | int, input: models.AttributeAnswers
    ) -> models.AttributeAnswers:
        """Replace only your own member's optional answers."""
        return cast(
            models.AttributeAnswers,
            self._request(
                "PUT", f"/v2/members/{_segment(str(local_id))}/attributes", body=input
            ),
        )

    def feed(
        self,
        local_id: str | int,
        input: models.AttributeFeedRequest,
        request_ref: str | None = None,
        *,
        profile_video_playback: bool | None = None,
    ) -> models.AttributeFeedPage:
        """Request a feed with localized profile fields and optional search conditions."""
        return cast(
            models.AttributeFeedPage,
            self._request(
                "POST",
                f"/v2/members/{_segment(str(local_id))}/attribute-feed",
                body=_without_intent(input),
                headers={
                    "X-Feed-Request-Ref": request_ref,
                    **_playback_headers(profile_video_playback),
                },
            ),
        )


class Actions:
    def __init__(self, request: Request) -> None:
        self._request = request

    def get_member(self, local_id: str | int) -> models.MemberActions:
        return cast(
            models.MemberActions,
            self._request("GET", f"/v2/members/{_segment(str(local_id))}/actions"),
        )

    def set_member(
        self, local_id: str | int, input: models.MemberActions
    ) -> models.MemberActions:
        """Replace member overrides using network_id and revision from get_member."""
        return cast(
            models.MemberActions,
            self._request(
                "PUT", f"/v2/members/{_segment(str(local_id))}/actions", body=input
            ),
        )


class Audience:
    def __init__(self, request: Request) -> None:
        self._request = request

    def get_partner(self) -> models.Audience:
        """Read your platform's mandatory audience rules."""
        return cast(models.Audience, self._request("GET", "/v2/integration/audience"))

    def set_partner(self, input: models.AudienceWrite) -> models.Audience:
        """Replace your platform's mandatory audience rules."""
        return cast(
            models.Audience,
            self._request("PUT", "/v2/integration/audience", body=input),
        )

    def get_member(self, local_id: str | int) -> models.Audience:
        """Read one of your members' additional audience rules."""
        return cast(
            models.Audience,
            self._request("GET", f"/v2/members/{_segment(str(local_id))}/audience"),
        )

    def set_member(
        self, local_id: str | int, input: models.AudienceWrite
    ) -> models.Audience:
        """Replace one member's additional audience rules."""
        return cast(
            models.Audience,
            self._request(
                "PUT", f"/v2/members/{_segment(str(local_id))}/audience", body=input
            ),
        )


class Exchange:
    def __init__(self, request: Request) -> None:
        self._request = request

    def get(self) -> models.ExchangeSettings:
        """Read your platform's exchange settings."""
        return cast(
            models.ExchangeSettings, self._request("GET", "/v2/integration/exchange")
        )

    def set(self, input: models.ExchangeWrite) -> models.ExchangeSettings:
        """Replace the list of platforms allowed to exchange profiles with yours."""
        return cast(
            models.ExchangeSettings,
            self._request("PUT", "/v2/integration/exchange", body=input),
        )


class Reactions:
    def __init__(self, request: Request) -> None:
        self._request = request

    def submit(self, input: models.ReactionOperation) -> models.ReactionReceipt:
        """Record a single like or pass with a durable receipt."""
        return cast(
            models.ReactionReceipt,
            self._request("POST", "/v2/reaction-operations", body=input),
        )

    def receipt(self, id: str) -> models.ReactionReceipt:
        """Look up a committed reaction without submitting it again."""
        return cast(
            models.ReactionReceipt,
            self._request("GET", f"/v2/reaction-operations/{_segment(str(id))}"),
        )


class Members:
    def __init__(self, request: Request) -> None:
        self._request = request

    def remove_with_options(self, local_id: str, filters: Query) -> dict[str, Any]:
        """Supports network_id, requested_at and reason."""
        return cast(
            dict[str, Any],
            self._request("DELETE", f"/v2/members/{_segment(local_id)}", query=filters),
        )

    def summaries(self, filters: Query | None = None) -> models.MemberSummaries:
        """Reconcile your own profiles in this environment."""
        return cast(
            models.MemberSummaries, self._request("GET", "/v2/members", query=filters)
        )

    def status(self, local_id: str | int) -> models.MemberStatus:
        """Check the current moderation decision for your own member."""
        return cast(
            models.MemberStatus,
            self._request("GET", f"/v2/members/{_segment(str(local_id))}/status"),
        )

    def counters(self, local_id: str | int) -> models.MemberCounters:
        """Counts for the home screen without downloading profiles or conversations."""
        return cast(
            models.MemberCounters,
            self._request("GET", f"/v2/members/{_segment(str(local_id))}/counters"),
        )

    def patch(self, local_id: str | int, changes: Payload) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "PATCH", f"/v2/members/{_segment(str(local_id))}", body=changes
            ),
        )

    def upsert(self, id: str | int, profile: Payload) -> models.MemberResult:
        return cast(
            models.MemberResult,
            self._request("PUT", f"/v2/members/{_segment(str(id))}", body=profile),
        )

    def upsert_batch(self, items: Sequence[Payload]) -> models.BatchResult:
        return cast(
            models.BatchResult,
            self._request("PUT", "/v2/members", body={"items": items}),
        )

    def touch_batch(self, external_ids: Sequence[str | int]) -> models.ActivityResult:
        return cast(
            models.ActivityResult,
            self._request("POST", "/v2/activity", body={"local_ids": external_ids}),
        )

    def touch(self, id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any], self._request("POST", f"/v2/members/{_segment(id)}/active")
        )

    def deactivate(self, id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request("POST", f"/v2/members/{_segment(id)}/deactivate"),
        )

    def restore(self, id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any], self._request("POST", f"/v2/members/{_segment(id)}/restore")
        )

    def reinstate(self, id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request("POST", f"/v2/members/{_segment(id)}/reinstate"),
        )

    def remove(self, id: str, reason: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "DELETE", f"/v2/members/{_segment(id)}", query={"reason": reason}
            ),
        )


class Feed:
    def __init__(self, request: Request) -> None:
        self._request = request

    def list(
        self,
        id: str,
        filters: FeedFilters | None = None,
        request_ref: str | None = None,
        *,
        profile_video_playback: bool | None = None,
    ) -> models.FeedPage:
        return cast(
            models.FeedPage,
            self._request(
                "GET",
                f"/v2/members/{_segment(id)}/feed",
                query=_feed_query(filters),
                headers={
                    "X-Feed-Request-Ref": request_ref,
                    **_playback_headers(profile_video_playback),
                },
            ),
        )


class Likes:
    def __init__(self, request: Request) -> None:
        self._request = request

    def dislike_partial(self, items: list[Payload]) -> dict[str, Any]:
        """Request per-item results for a batch of passes."""
        return cast(
            dict[str, Any],
            self._request(
                "POST", "/v2/dislikes", query={"partial": True}, body={"items": items}
            ),
        )

    def undo_dislike_with_options(
        self, network_id: str, filters: Query, action_ref: str | None = None
    ) -> dict[str, Any]:
        """Supports local_id and include=profile."""
        return cast(
            dict[str, Any],
            self._request(
                "DELETE",
                f"/v2/dislikes/{_segment(network_id)}",
                query=filters,
                headers={"X-Action-Ref": action_ref},
            ),
        )

    def withdraw_with_options(
        self, network_id: str, filters: Query, action_ref: str | None = None
    ) -> dict[str, Any]:
        """Supports local_id and include=profile."""
        return cast(
            dict[str, Any],
            self._request(
                "DELETE",
                f"/v2/likes/{_segment(network_id)}",
                query=filters,
                headers={"X-Action-Ref": action_ref},
            ),
        )

    def page(
        self,
        local_id: str,
        filters: Query,
        *,
        profile_video_playback: bool | None = None,
    ) -> dict[str, Any]:
        """Supports direction, count_only, limit and cursor."""
        return cast(
            dict[str, Any],
            self._request(
                "GET",
                f"/v2/members/{_segment(local_id)}/likes",
                query=filters,
                headers=_playback_headers(profile_video_playback),
            ),
        )

    def incoming(
        self,
        local_id: str | int,
        network_id: str,
        *,
        profile_video_playback: bool | None = None,
    ) -> models.IncomingLikeResult:
        """Open a like notification or find the resulting match."""
        return cast(
            models.IncomingLikeResult,
            self._request(
                "GET",
                f"/v2/members/{_segment(str(local_id))}/likes/{_segment(str(network_id))}",
                headers=_playback_headers(profile_video_playback),
            ),
        )

    def create(self, like: Payload, action_ref: str | None = None) -> models.LikeResult:
        return cast(
            models.LikeResult,
            self._request(
                "POST", "/v2/likes", body=like, headers={"X-Action-Ref": action_ref}
            ),
        )

    def withdraw(
        self, sender: str, to: str, action_ref: str | None = None
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "DELETE",
                f"/v2/likes/{_segment(to)}",
                query={"from": sender},
                headers={"X-Action-Ref": action_ref},
            ),
        )

    def undo_dislike(
        self, sender: str, to: str, action_ref: str | None = None
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "DELETE",
                f"/v2/dislikes/{_segment(to)}",
                query={"from": sender},
                headers={"X-Action-Ref": action_ref},
            ),
        )

    def dislike(self, sender: str, to: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request("POST", "/v2/dislikes", body={"from": sender, "to": to}),
        )

    def dislike_batch(self, items: Sequence[Payload]) -> dict[str, Any]:
        return cast(
            dict[str, Any], self._request("POST", "/v2/dislikes", body={"items": items})
        )

    def list(
        self,
        id: str,
        limit: int | None = None,
        *,
        profile_video_playback: bool | None = None,
    ) -> models.LikePage:
        return cast(
            models.LikePage,
            self._request(
                "GET",
                f"/v2/members/{_segment(id)}/likes",
                query={"limit": limit},
                headers=_playback_headers(profile_video_playback),
            ),
        )


class Integration:
    def __init__(self, request: Request) -> None:
        self._request = request

    def get(self) -> models.Integration:
        return cast(models.Integration, self._request("GET", "/v2/integration"))

    def update(self, input: models.IntegrationUpdate) -> models.Integration:
        return cast(
            models.Integration, self._request("PATCH", "/v2/integration", body=input)
        )


class Media:
    def __init__(self, request: Request) -> None:
        self._request = request

    def get_video(self, asset: str, byte_range: str | None = None) -> MediaResponse:
        return cast(
            MediaResponse,
            self._request(
                "GET",
                f"/v2/media/video/{_segment(asset)}",
                headers={"Range": byte_range},
                media=("video/mp4", "image/jpeg", "image/png", "image/webp"),
            ),
        )

    def head_video(self, asset: str, byte_range: str | None = None) -> MediaResponse:
        return cast(
            MediaResponse,
            self._request(
                "HEAD",
                f"/v2/media/video/{_segment(asset)}",
                headers={"Range": byte_range},
                media=("video/mp4", "image/jpeg", "image/png", "image/webp"),
            ),
        )


class Matches:
    def capabilities(self, match_id: str, viewer: str) -> models.MatchCapabilities:
        return cast(
            models.MatchCapabilities,
            self._request(
                "GET",
                f"/v2/matches/{_segment(match_id)}/capabilities",
                query={"as": viewer},
            ),
        )

    def __init__(self, request: Request) -> None:
        self._request = request

    def page(self, local_id: str, filters: Query) -> dict[str, Any]:
        """Supports include=last_message, limit and cursor."""
        return cast(
            dict[str, Any],
            self._request(
                "GET", f"/v2/members/{_segment(local_id)}/matches", query=filters
            ),
        )

    def get(self, match_id: str, local_id: str | int) -> models.MatchDetails:
        """Get one open match for a participant."""
        return cast(
            models.MatchDetails,
            self._request(
                "GET",
                f"/v2/matches/{_segment(str(match_id))}",
                query={"local_id": local_id},
            ),
        )

    def list(self, id: str) -> models.MatchPage:
        return cast(
            models.MatchPage,
            self._request("GET", f"/v2/members/{_segment(id)}/matches"),
        )

    def end(
        self, match_id: str, by: str, erase: bool = False, cooldown_days: int = 30
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "DELETE",
                f"/v2/matches/{_segment(match_id)}",
                query={"by": by, "erase": erase, "cooldown_days": cooldown_days},
            ),
        )

    def clear_history(self, match_id: str, actor: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "POST", f"/v2/matches/{_segment(match_id)}/clear", body={"as": actor}
            ),
        )


class Messages:
    def send_photo(
        self, match_id: str, input: models.PhotoMessageInput
    ) -> models.Message:
        return cast(
            models.Message,
            self._request(
                "POST",
                f"/v2/matches/{_segment(match_id)}/photos",
                body=input,
            ),
        )

    def send_voice(
        self, match_id: str, input: models.VoiceMessageInput
    ) -> models.Message:
        return cast(
            models.Message,
            self._request(
                "POST",
                f"/v2/matches/{_segment(match_id)}/voice",
                body=input,
            ),
        )

    def send_video_note(
        self, match_id: str, input: models.VideoNoteInput
    ) -> models.Message:
        return cast(
            models.Message,
            self._request(
                "POST",
                f"/v2/matches/{_segment(match_id)}/video-note",
                body=input,
            ),
        )

    def get_photo(self, match_id: str, message_id: str, viewer: str) -> MediaResponse:
        path = f"/v2/matches/{_segment(match_id)}/messages/{_segment(message_id)}/photo"
        return cast(
            MediaResponse,
            self._request(
                "GET",
                path,
                query={"as": viewer},
                media=("image/jpeg",),
            ),
        )

    def get_voice(
        self, match_id: str, message_id: str, viewer: str, byte_range: str | None = None
    ) -> MediaResponse:
        path = f"/v2/matches/{_segment(match_id)}/messages/{_segment(message_id)}/voice"
        return cast(
            MediaResponse,
            self._request(
                "GET",
                path,
                query={"as": viewer},
                headers={"Range": byte_range},
                media=("audio/mp4",),
            ),
        )

    def get_video_note(
        self, match_id: str, message_id: str, viewer: str, byte_range: str | None = None
    ) -> MediaResponse:
        path = f"/v2/matches/{_segment(match_id)}/messages/{_segment(message_id)}/video-note"
        return cast(
            MediaResponse,
            self._request(
                "GET",
                path,
                query={"as": viewer},
                headers={"Range": byte_range},
                media=("video/mp4",),
            ),
        )

    def set_like(
        self, match_id: str, message_id: str, viewer: str, liked: bool
    ) -> None:
        path = f"/v2/matches/{_segment(match_id)}/messages/{_segment(message_id)}/like"
        self._request("PUT", path, body={"as": viewer, "liked": liked})

    def __init__(self, request: Request) -> None:
        self._request = request

    def page(self, match_id: str, filters: Query) -> dict[str, Any]:
        """Supports local_id, include, before, after and limit."""
        return cast(
            dict[str, Any],
            self._request(
                "GET", f"/v2/matches/{_segment(match_id)}/messages", query=filters
            ),
        )

    def remove(
        self, match_id: str, message_id: str, local_id: str | int
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "DELETE",
                f"/v2/matches/{_segment(str(match_id))}/messages/{_segment(str(message_id))}",
                query={"local_id": local_id},
            ),
        )

    def mark_read_with_sharing(
        self, match_id: str, local_id: str | int, up_to: str, share: bool
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "POST",
                f"/v2/matches/{_segment(str(match_id))}/read",
                body={"local_id": local_id, "up_to": up_to, "share": share},
            ),
        )

    def send(self, match_id: str, message: Payload) -> models.Message:
        return cast(
            models.Message,
            self._request(
                "POST", f"/v2/matches/{_segment(match_id)}/messages", body=message
            ),
        )

    def list(
        self,
        match_id: str,
        actor: str,
        before: str | None = None,
        limit: int | None = None,
    ) -> models.MessagePage:
        return cast(
            models.MessagePage,
            self._request(
                "GET",
                f"/v2/matches/{_segment(match_id)}/messages",
                query={"as": actor, "before": before, "limit": limit},
            ),
        )

    def mark_read(self, match_id: str, actor: str, up_to: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "POST",
                f"/v2/matches/{_segment(match_id)}/read",
                body={"as": actor, "up_to": up_to},
            ),
        )


class Events:
    def __init__(self, request: Request) -> None:
        self._request = request

    def list(self, after: int = 0, limit: int = 100) -> models.EventPage:
        return cast(
            models.EventPage,
            self._request("GET", "/v2/events", query={"after": after, "limit": limit}),
        )


class Moderation:
    def __init__(self, request: Request) -> None:
        self._request = request

    def blocks(self, local_id: str | int, after: str | None = None) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "GET",
                f"/v2/members/{_segment(str(local_id))}/blocks",
                query={"after": after},
            ),
        )

    def unblock(self, local_id: str | int, block_id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "DELETE",
                f"/v2/members/{_segment(str(local_id))}/blocks/{_segment(str(block_id))}",
            ),
        )

    def member(self, local_id: str | int) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request("GET", "/v2/moderation/member", query={"local_id": local_id}),
        )

    def member_action(self, input: Payload) -> dict[str, Any]:
        return cast(
            dict[str, Any], self._request("POST", "/v2/moderation/member", body=input)
        )

    def cases(
        self, state: str | None = None, offset: int | None = None
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "GET", "/v2/moderation/cases", query={"state": state, "offset": offset}
            ),
        )

    def evidence(self, case_id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "POST", f"/v2/moderation/cases/{_segment(str(case_id))}/evidence"
            ),
        )

    def material(self, case_id: str, item_id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "POST",
                f"/v2/moderation/cases/{_segment(str(case_id))}/materials/{_segment(str(item_id))}",
            ),
        )

    def context(self, case_id: str, item_id: str, reason: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "POST",
                f"/v2/moderation/cases/{_segment(str(case_id))}/materials/{_segment(str(item_id))}/context",
                body={"reason": reason},
            ),
        )

    def act(self, input: Payload) -> dict[str, Any]:
        return cast(
            dict[str, Any], self._request("POST", "/v2/moderation/actions", body=input)
        )

    def report_item(self, input: Payload) -> dict[str, Any]:
        return cast(dict[str, Any], self._request("POST", "/v2/reports", body=input))

    def block(self, sender: str, to: str, erase: bool = False) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "POST", "/v2/blocks", body={"from": sender, "to": to, "erase": erase}
            ),
        )

    def report(
        self, sender: str, to: str, reason: str, comment: str = ""
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "POST",
                "/v2/reports",
                body={"from": sender, "to": to, "reason": reason, "comment": comment},
            ),
        )


class Photos:
    def __init__(self, request: Request) -> None:
        self._request = request

    def dispute(self, id: str) -> models.PhotoCheck:
        """Request manual review at the user’s request."""
        return cast(
            models.PhotoCheck,
            self._request("POST", f"/v2/photo-checks/{_segment(str(id))}/dispute"),
        )

    def create_check(
        self, ref: str, lang: str, return_url: str, photos: Sequence[Payload]
    ) -> models.PhotoCheck:
        return cast(
            models.PhotoCheck,
            self._request(
                "POST",
                "/v2/photo-checks",
                body={
                    "ref": ref,
                    "lang": lang,
                    "return_url": return_url,
                    "photos": photos,
                },
            ),
        )

    def get_check(self, id: str) -> models.PhotoCheck:
        return cast(
            models.PhotoCheck, self._request("GET", f"/v2/photo-checks/{_segment(id)}")
        )

    def browse(
        self, viewer: str, peer: str, key: str, size: str | None = None
    ) -> Photo:
        return cast(
            Photo,
            self._request(
                "GET",
                f"/v2/members/{_segment(viewer)}/photos/{_segment(peer)}/{_segment(key)}",
                query={"size": size},
            ),
        )


class Commerce:
    def send_superlike(self, like: Payload, action_ref: str) -> models.LikeResult:
        """Send a paid superlike. A new decision requires a fresh reference."""
        if like.get("super") is not True:
            raise ValueError("Expected super: true")
        return cast(
            models.LikeResult,
            self._request(
                "POST",
                "/v2/commerce/superlikes",
                body=like,
                headers={"X-Action-Ref": action_ref},
            ),
        )

    def resolve_superlike(self, action_ref: str) -> models.SuperlikeResolution:
        """Finalize an uncertain send. Only cancelled authorizes a refund."""
        return cast(
            models.SuperlikeResolution,
            self._request(
                "POST",
                "/v2/commerce/superlikes/resolve",
                body={},
                headers={"X-Action-Ref": action_ref},
            ),
        )

    def __init__(self, request: Request) -> None:
        self._request = request

    def catalog(
        self,
    ) -> dict[str, Any]:
        return cast(dict[str, Any], self._request("GET", "/v2/commerce/catalog"))

    def balance(
        self,
    ) -> dict[str, Any]:
        return cast(dict[str, Any], self._request("GET", "/v2/commerce/balance"))

    def quote(self, member: str, sku: str, quantity: int) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "POST",
                "/v2/commerce/quotes",
                body={"member": member, "sku": sku, "quantity": quantity},
            ),
        )

    def order(self, quote_id: str, external_order_ref: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "POST",
                "/v2/commerce/orders",
                body={"quote_id": quote_id, "external_order_ref": external_order_ref},
            ),
        )

    def grants(self, id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request("GET", f"/v2/members/{_segment(id)}/entitlements"),
        )

    def incognito(self, id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request("GET", f"/v2/members/{_segment(id)}/incognito"),
        )

    def set_incognito(self, id: str, enabled: bool) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "PUT",
                f"/v2/members/{_segment(id)}/incognito",
                body={"enabled": enabled},
            ),
        )

    def boost(self, id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any], self._request("GET", f"/v2/members/{_segment(id)}/boost")
        )

    def set_delivery(self, format: str, enabled: bool) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "PUT",
                "/v2/commerce/delivery",
                body={"format": format, "enabled": enabled},
            ),
        )


class Mcp:
    def demo(self, method: str, params: Payload | None = None) -> Any:
        request: dict[str, Any] = {"jsonrpc": "2.0", "id": 1, "method": method}
        if params is not None:
            request["params"] = params
        return self._request(
            "POST",
            "/mcp/demo",
            body=request,
            headers={"Accept": "application/json, text/event-stream"},
        )

    def __init__(self, request: Request) -> None:
        self._request = request

    def call(self, method: str, params: Payload | None = None) -> Any:
        return self._request(
            "POST",
            "/mcp",
            body={
                "jsonrpc": "2.0",
                "id": 1,
                "method": method,
                **({"params": params} if params is not None else {}),
            },
        )


class Client:
    def __init__(
        self,
        api_key: str = "",
        *,
        origin: str = "https://api.pereval.dating",
        commerce_key: str = "",
        mcp_key: str = "",
        webhook_secret: str = "",
        timeout: float = 20,
        transport: Sender | httpx.BaseTransport | None = None,
        middleware: Sequence[Middleware] = (),
        logger: Logger | None = None,
    ):
        if timeout <= 0:
            raise ValueError("Invalid timeout")
        self._protocol = Protocol(api_key, origin, commerce_key, mcp_key)
        self.webhooks = Webhooks(webhook_secret)
        self._logger = logger
        self._timeout = timeout
        self._closed = False
        self._http: Any = None
        self._send: Sender
        if callable(transport):
            self._send = transport
        else:
            try:
                import httpx
            except ImportError:
                if transport is not None:
                    raise
                self._send = stdlib_transport
            else:
                self._http = httpx.Client(timeout=timeout, transport=transport)
                self._send = httpx_transport(self._http)
        for layer in reversed(middleware):
            self._send = layer(self._send)
        self.health = Health(self._request)
        self.capabilities = Capabilities(self._request)
        self.languages = Languages(self._request)
        self.attributes = Attributes(self._request)
        self.actions = Actions(self._request)
        self.audience = Audience(self._request)
        self.exchange = Exchange(self._request)
        self.reactions = Reactions(self._request)
        self.members = Members(self._request)
        self.feed = Feed(self._request)
        self.likes = Likes(self._request)
        self.matches = Matches(self._request)
        self.messages = Messages(self._request)
        self.events = Events(self._request)
        self.moderation = Moderation(self._request)
        self.photos = Photos(self._request)
        self.commerce = Commerce(self._request)
        self.mcp = Mcp(self._request)
        self.integration = Integration(self._request)
        self.media = Media(self._request)

    def _request(
        self,
        method: str,
        path: str,
        *,
        body: Payload | None = None,
        query: Query | None = None,
        headers: Mapping[str, str | None] | None = None,
        media: tuple[str, ...] = (),
    ) -> Any:
        if self._closed:
            raise RuntimeError("Client is closed")
        request = self._protocol.build(method, path, body, query, headers)
        request.timeout = self._timeout
        start = monotonic()
        status = None
        success = False
        try:
            response = self._send(request)
            status = response.status_code
            result = decode(path, response, response.content, method, media)
            success = True
            return result
        finally:
            if self._logger is not None:
                entry: LogEntry = {
                    "method": method,
                    "status": status,
                    "duration_ms": (monotonic() - start) * 1000,
                    "level": "info"
                    if success
                    else "warning"
                    if status is not None and 400 <= status < 500
                    else "error",
                }
                try:
                    self._logger(entry)
                except Exception:
                    pass

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._http is not None:
            self._http.close()

    def __enter__(self) -> Client:
        return self

    def __exit__(
        self,
        typ: type[BaseException] | None,
        value: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self.close()

from __future__ import annotations

from collections.abc import Awaitable, Callable, Mapping, Sequence
from time import monotonic
from types import TracebackType
from typing import TYPE_CHECKING, Any, cast

if TYPE_CHECKING:
    import httpx
from inspect import isawaitable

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
    AsyncLogger,
    AsyncMiddleware,
    AsyncSender,
    LogEntry,
    Logger,
    async_httpx_transport,
    async_stdlib_transport,
)

AsyncRequest = Callable[..., Awaitable[Any]]


class AsyncHealth:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def live(
        self,
    ) -> dict[str, Any]:
        return cast(dict[str, Any], await self._request("GET", "/healthz"))

    async def ready(
        self,
    ) -> dict[str, Any]:
        return cast(dict[str, Any], await self._request("GET", "/readyz"))


class AsyncCapabilities:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def get(
        self,
    ) -> models.Capabilities:
        return cast(models.Capabilities, await self._request("GET", "/v2/capabilities"))


class AsyncLanguages:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def list(
        self,
    ) -> models.LanguageList:
        return cast(models.LanguageList, await self._request("GET", "/v2/languages"))


class AsyncAttributes:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def definitions(self) -> models.AttributeDefinitions:
        """List voluntary versioned definitions for manual bindings."""
        return cast(
            models.AttributeDefinitions,
            await self._request("GET", "/v2/integration/attribute-definitions"),
        )

    async def catalogs(self, partner_id: str | None = None) -> models.MappingCatalogs:
        """List partners with published fields or fetch a selected catalog."""
        return cast(
            models.MappingCatalogs,
            await self._request(
                "GET",
                "/v2/integration/attribute-catalogs",
                query={"partner_id": partner_id},
            ),
        )

    async def get_catalog(self) -> models.AttributeCatalog:
        """Read the authenticated platform's profile fields."""
        return cast(
            models.AttributeCatalog,
            await self._request("GET", "/v2/integration/attributes"),
        )

    async def set_catalog(
        self, input: models.AttributeCatalog
    ) -> models.AttributeCatalog:
        """Replace the authenticated platform's profile fields."""
        return cast(
            models.AttributeCatalog,
            await self._request("PUT", "/v2/integration/attributes", body=input),
        )

    async def get_mappings(self) -> models.MappingSettings:
        """Read your mapping settings and warnings."""
        return cast(
            models.MappingSettings,
            await self._request("GET", "/v2/integration/attribute-mappings"),
        )

    async def set_mappings(self, input: models.MappingConfig) -> models.MappingSettings:
        """Replace published fields, common bindings and private rules."""
        return cast(
            models.MappingSettings,
            await self._request(
                "PUT", "/v2/integration/attribute-mappings", body=input
            ),
        )

    async def preview(self, input: models.MappingPreview) -> models.MappingResult:
        """Test one condition against an invented answer."""
        return cast(
            models.MappingResult,
            await self._request(
                "POST", "/v2/integration/attribute-mappings/preview", body=input
            ),
        )

    async def get_answers(self, local_id: str | int) -> models.AttributeAnswers:
        """Read your own member's approved display answers and revision."""
        return cast(
            models.AttributeAnswers,
            await self._request(
                "GET", f"/v2/members/{_segment(str(local_id))}/attributes"
            ),
        )

    async def set_answers(
        self, local_id: str | int, input: models.AttributeAnswers
    ) -> models.AttributeAnswers:
        """Replace only your own member's optional answers."""
        return cast(
            models.AttributeAnswers,
            await self._request(
                "PUT", f"/v2/members/{_segment(str(local_id))}/attributes", body=input
            ),
        )

    async def feed(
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
            await self._request(
                "POST",
                f"/v2/members/{_segment(str(local_id))}/attribute-feed",
                body=_without_intent(input),
                headers={
                    "X-Feed-Request-Ref": request_ref,
                    **_playback_headers(profile_video_playback),
                },
            ),
        )


class AsyncActions:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def get_member(self, local_id: str | int) -> models.MemberActions:
        return cast(
            models.MemberActions,
            await self._request(
                "GET", f"/v2/members/{_segment(str(local_id))}/actions"
            ),
        )

    async def set_member(
        self, local_id: str | int, input: models.MemberActions
    ) -> models.MemberActions:
        """Replace member overrides using network_id and revision from get_member."""
        return cast(
            models.MemberActions,
            await self._request(
                "PUT", f"/v2/members/{_segment(str(local_id))}/actions", body=input
            ),
        )


class AsyncAudience:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def get_partner(self) -> models.Audience:
        """Read your platform's mandatory audience rules."""
        return cast(
            models.Audience, await self._request("GET", "/v2/integration/audience")
        )

    async def set_partner(self, input: models.AudienceWrite) -> models.Audience:
        """Replace your platform's mandatory audience rules."""
        return cast(
            models.Audience,
            await self._request("PUT", "/v2/integration/audience", body=input),
        )

    async def get_member(self, local_id: str | int) -> models.Audience:
        """Read one of your members' additional audience rules."""
        return cast(
            models.Audience,
            await self._request(
                "GET", f"/v2/members/{_segment(str(local_id))}/audience"
            ),
        )

    async def set_member(
        self, local_id: str | int, input: models.AudienceWrite
    ) -> models.Audience:
        """Replace one member's additional audience rules."""
        return cast(
            models.Audience,
            await self._request(
                "PUT", f"/v2/members/{_segment(str(local_id))}/audience", body=input
            ),
        )


class AsyncExchange:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def get(self) -> models.ExchangeSettings:
        """Read your platform's exchange settings."""
        return cast(
            models.ExchangeSettings,
            await self._request("GET", "/v2/integration/exchange"),
        )

    async def set(self, input: models.ExchangeWrite) -> models.ExchangeSettings:
        """Replace the list of platforms allowed to exchange profiles with yours."""
        return cast(
            models.ExchangeSettings,
            await self._request("PUT", "/v2/integration/exchange", body=input),
        )


class AsyncReactions:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def submit(self, input: models.ReactionOperation) -> models.ReactionReceipt:
        """Record a single like or pass with a durable receipt."""
        return cast(
            models.ReactionReceipt,
            await self._request("POST", "/v2/reaction-operations", body=input),
        )

    async def receipt(self, id: str) -> models.ReactionReceipt:
        """Look up a committed reaction without submitting it again."""
        return cast(
            models.ReactionReceipt,
            await self._request("GET", f"/v2/reaction-operations/{_segment(str(id))}"),
        )


class AsyncMembers:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def remove_with_options(
        self, local_id: str, filters: Query
    ) -> dict[str, Any]:
        """Supports network_id, requested_at and reason."""
        return cast(
            dict[str, Any],
            await self._request(
                "DELETE", f"/v2/members/{_segment(local_id)}", query=filters
            ),
        )

    async def summaries(self, filters: Query | None = None) -> models.MemberSummaries:
        """Reconcile your own profiles in this environment."""
        return cast(
            models.MemberSummaries,
            await self._request("GET", "/v2/members", query=filters),
        )

    async def status(self, local_id: str | int) -> models.MemberStatus:
        """Check the current moderation decision for your own member."""
        return cast(
            models.MemberStatus,
            await self._request("GET", f"/v2/members/{_segment(str(local_id))}/status"),
        )

    async def counters(self, local_id: str | int) -> models.MemberCounters:
        """Counts for the home screen without downloading profiles or conversations."""
        return cast(
            models.MemberCounters,
            await self._request(
                "GET", f"/v2/members/{_segment(str(local_id))}/counters"
            ),
        )

    async def patch(self, local_id: str | int, changes: Payload) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "PATCH", f"/v2/members/{_segment(str(local_id))}", body=changes
            ),
        )

    async def upsert(self, id: str | int, profile: Payload) -> models.MemberResult:
        return cast(
            models.MemberResult,
            await self._request(
                "PUT", f"/v2/members/{_segment(str(id))}", body=profile
            ),
        )

    async def upsert_batch(self, items: Sequence[Payload]) -> models.BatchResult:
        return cast(
            models.BatchResult,
            await self._request("PUT", "/v2/members", body={"items": items}),
        )

    async def touch_batch(
        self, external_ids: Sequence[str | int]
    ) -> models.ActivityResult:
        return cast(
            models.ActivityResult,
            await self._request(
                "POST", "/v2/activity", body={"local_ids": external_ids}
            ),
        )

    async def touch(self, id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request("POST", f"/v2/members/{_segment(id)}/active"),
        )

    async def deactivate(self, id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request("POST", f"/v2/members/{_segment(id)}/deactivate"),
        )

    async def restore(self, id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request("POST", f"/v2/members/{_segment(id)}/restore"),
        )

    async def reinstate(self, id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request("POST", f"/v2/members/{_segment(id)}/reinstate"),
        )

    async def remove(self, id: str, reason: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "DELETE", f"/v2/members/{_segment(id)}", query={"reason": reason}
            ),
        )


class AsyncFeed:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def list(
        self,
        id: str,
        filters: FeedFilters | None = None,
        request_ref: str | None = None,
        *,
        profile_video_playback: bool | None = None,
    ) -> models.FeedPage:
        return cast(
            models.FeedPage,
            await self._request(
                "GET",
                f"/v2/members/{_segment(id)}/feed",
                query=_feed_query(filters),
                headers={
                    "X-Feed-Request-Ref": request_ref,
                    **_playback_headers(profile_video_playback),
                },
            ),
        )


class AsyncLikes:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def dislike_partial(self, items: list[Payload]) -> dict[str, Any]:
        """Request per-item results for a batch of passes."""
        return cast(
            dict[str, Any],
            await self._request(
                "POST", "/v2/dislikes", query={"partial": True}, body={"items": items}
            ),
        )

    async def undo_dislike_with_options(
        self, network_id: str, filters: Query, action_ref: str | None = None
    ) -> dict[str, Any]:
        """Supports local_id and include=profile."""
        return cast(
            dict[str, Any],
            await self._request(
                "DELETE",
                f"/v2/dislikes/{_segment(network_id)}",
                query=filters,
                headers={"X-Action-Ref": action_ref},
            ),
        )

    async def withdraw_with_options(
        self, network_id: str, filters: Query, action_ref: str | None = None
    ) -> dict[str, Any]:
        """Supports local_id and include=profile."""
        return cast(
            dict[str, Any],
            await self._request(
                "DELETE",
                f"/v2/likes/{_segment(network_id)}",
                query=filters,
                headers={"X-Action-Ref": action_ref},
            ),
        )

    async def page(
        self,
        local_id: str,
        filters: Query,
        *,
        profile_video_playback: bool | None = None,
    ) -> dict[str, Any]:
        """Supports direction, count_only, limit and cursor."""
        return cast(
            dict[str, Any],
            await self._request(
                "GET",
                f"/v2/members/{_segment(local_id)}/likes",
                query=filters,
                headers=_playback_headers(profile_video_playback),
            ),
        )

    async def incoming(
        self,
        local_id: str | int,
        network_id: str,
        *,
        profile_video_playback: bool | None = None,
    ) -> models.IncomingLikeResult:
        """Open a like notification or find the resulting match."""
        return cast(
            models.IncomingLikeResult,
            await self._request(
                "GET",
                f"/v2/members/{_segment(str(local_id))}/likes/{_segment(str(network_id))}",
                headers=_playback_headers(profile_video_playback),
            ),
        )

    async def create(
        self, like: Payload, action_ref: str | None = None
    ) -> models.LikeResult:
        return cast(
            models.LikeResult,
            await self._request(
                "POST", "/v2/likes", body=like, headers={"X-Action-Ref": action_ref}
            ),
        )

    async def withdraw(
        self, sender: str, to: str, action_ref: str | None = None
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "DELETE",
                f"/v2/likes/{_segment(to)}",
                query={"from": sender},
                headers={"X-Action-Ref": action_ref},
            ),
        )

    async def undo_dislike(
        self, sender: str, to: str, action_ref: str | None = None
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "DELETE",
                f"/v2/dislikes/{_segment(to)}",
                query={"from": sender},
                headers={"X-Action-Ref": action_ref},
            ),
        )

    async def dislike(self, sender: str, to: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "POST", "/v2/dislikes", body={"from": sender, "to": to}
            ),
        )

    async def dislike_batch(self, items: Sequence[Payload]) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request("POST", "/v2/dislikes", body={"items": items}),
        )

    async def list(
        self,
        id: str,
        limit: int | None = None,
        *,
        profile_video_playback: bool | None = None,
    ) -> models.LikePage:
        return cast(
            models.LikePage,
            await self._request(
                "GET",
                f"/v2/members/{_segment(id)}/likes",
                query={"limit": limit},
                headers=_playback_headers(profile_video_playback),
            ),
        )


class AsyncIntegration:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def get(self) -> models.Integration:
        return cast(models.Integration, await self._request("GET", "/v2/integration"))

    async def update(self, input: models.IntegrationUpdate) -> models.Integration:
        return cast(
            models.Integration,
            await self._request("PATCH", "/v2/integration", body=input),
        )


class AsyncMedia:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def get_video(
        self, asset: str, byte_range: str | None = None
    ) -> MediaResponse:
        return cast(
            MediaResponse,
            await self._request(
                "GET",
                f"/v2/media/video/{_segment(asset)}",
                headers={"Range": byte_range},
                media=("video/mp4", "image/jpeg", "image/png", "image/webp"),
            ),
        )

    async def head_video(
        self, asset: str, byte_range: str | None = None
    ) -> MediaResponse:
        return cast(
            MediaResponse,
            await self._request(
                "HEAD",
                f"/v2/media/video/{_segment(asset)}",
                headers={"Range": byte_range},
                media=("video/mp4", "image/jpeg", "image/png", "image/webp"),
            ),
        )


class AsyncMatches:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def page(self, local_id: str, filters: Query) -> dict[str, Any]:
        """Supports include=last_message, limit and cursor."""
        return cast(
            dict[str, Any],
            await self._request(
                "GET", f"/v2/members/{_segment(local_id)}/matches", query=filters
            ),
        )

    async def get(self, match_id: str, local_id: str | int) -> models.MatchDetails:
        """Get one open match for a participant."""
        return cast(
            models.MatchDetails,
            await self._request(
                "GET",
                f"/v2/matches/{_segment(str(match_id))}",
                query={"local_id": local_id},
            ),
        )

    async def capabilities(
        self, match_id: str, viewer: str
    ) -> models.MatchCapabilities:
        return cast(
            models.MatchCapabilities,
            await self._request(
                "GET",
                f"/v2/matches/{_segment(match_id)}/capabilities",
                query={"as": viewer},
            ),
        )

    async def list(self, id: str) -> models.MatchPage:
        return cast(
            models.MatchPage,
            await self._request("GET", f"/v2/members/{_segment(id)}/matches"),
        )

    async def end(
        self, match_id: str, by: str, erase: bool = False, cooldown_days: int = 30
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "DELETE",
                f"/v2/matches/{_segment(match_id)}",
                query={"by": by, "erase": erase, "cooldown_days": cooldown_days},
            ),
        )

    async def clear_history(self, match_id: str, actor: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "POST", f"/v2/matches/{_segment(match_id)}/clear", body={"as": actor}
            ),
        )


class AsyncMessages:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def page(self, match_id: str, filters: Query) -> dict[str, Any]:
        """Supports local_id, include, before, after and limit."""
        return cast(
            dict[str, Any],
            await self._request(
                "GET", f"/v2/matches/{_segment(match_id)}/messages", query=filters
            ),
        )

    async def remove(
        self, match_id: str, message_id: str, local_id: str | int
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "DELETE",
                f"/v2/matches/{_segment(str(match_id))}/messages/{_segment(str(message_id))}",
                query={"local_id": local_id},
            ),
        )

    async def mark_read_with_sharing(
        self, match_id: str, local_id: str | int, up_to: str, share: bool
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "POST",
                f"/v2/matches/{_segment(str(match_id))}/read",
                body={"local_id": local_id, "up_to": up_to, "share": share},
            ),
        )

    async def send_photo(
        self, match_id: str, input: models.PhotoMessageInput
    ) -> models.Message:
        return cast(
            models.Message,
            await self._request(
                "POST",
                f"/v2/matches/{_segment(match_id)}/photos",
                body=input,
            ),
        )

    async def send_voice(
        self, match_id: str, input: models.VoiceMessageInput
    ) -> models.Message:
        return cast(
            models.Message,
            await self._request(
                "POST",
                f"/v2/matches/{_segment(match_id)}/voice",
                body=input,
            ),
        )

    async def send_video_note(
        self, match_id: str, input: models.VideoNoteInput
    ) -> models.Message:
        return cast(
            models.Message,
            await self._request(
                "POST",
                f"/v2/matches/{_segment(match_id)}/video-note",
                body=input,
            ),
        )

    async def get_photo(
        self, match_id: str, message_id: str, viewer: str
    ) -> MediaResponse:
        path = f"/v2/matches/{_segment(match_id)}/messages/{_segment(message_id)}/photo"
        return cast(
            MediaResponse,
            await self._request(
                "GET",
                path,
                query={"as": viewer},
                media=("image/jpeg",),
            ),
        )

    async def get_voice(
        self, match_id: str, message_id: str, viewer: str, byte_range: str | None = None
    ) -> MediaResponse:
        path = f"/v2/matches/{_segment(match_id)}/messages/{_segment(message_id)}/voice"
        return cast(
            MediaResponse,
            await self._request(
                "GET",
                path,
                query={"as": viewer},
                headers={"Range": byte_range},
                media=("audio/mp4",),
            ),
        )

    async def get_video_note(
        self, match_id: str, message_id: str, viewer: str, byte_range: str | None = None
    ) -> MediaResponse:
        path = f"/v2/matches/{_segment(match_id)}/messages/{_segment(message_id)}/video-note"
        return cast(
            MediaResponse,
            await self._request(
                "GET",
                path,
                query={"as": viewer},
                headers={"Range": byte_range},
                media=("video/mp4",),
            ),
        )

    async def set_like(
        self, match_id: str, message_id: str, viewer: str, liked: bool
    ) -> None:
        path = f"/v2/matches/{_segment(match_id)}/messages/{_segment(message_id)}/like"
        await self._request("PUT", path, body={"as": viewer, "liked": liked})

    async def send(self, match_id: str, message: Payload) -> models.Message:
        return cast(
            models.Message,
            await self._request(
                "POST", f"/v2/matches/{_segment(match_id)}/messages", body=message
            ),
        )

    async def list(
        self,
        match_id: str,
        actor: str,
        before: str | None = None,
        limit: int | None = None,
    ) -> models.MessagePage:
        return cast(
            models.MessagePage,
            await self._request(
                "GET",
                f"/v2/matches/{_segment(match_id)}/messages",
                query={"as": actor, "before": before, "limit": limit},
            ),
        )

    async def mark_read(self, match_id: str, actor: str, up_to: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "POST",
                f"/v2/matches/{_segment(match_id)}/read",
                body={"as": actor, "up_to": up_to},
            ),
        )


class AsyncEvents:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def list(self, after: int = 0, limit: int = 100) -> models.EventPage:
        return cast(
            models.EventPage,
            await self._request(
                "GET", "/v2/events", query={"after": after, "limit": limit}
            ),
        )


class AsyncModeration:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def blocks(
        self, local_id: str | int, after: str | None = None
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "GET",
                f"/v2/members/{_segment(str(local_id))}/blocks",
                query={"after": after},
            ),
        )

    async def unblock(self, local_id: str | int, block_id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "DELETE",
                f"/v2/members/{_segment(str(local_id))}/blocks/{_segment(str(block_id))}",
            ),
        )

    async def member(self, local_id: str | int) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "GET", "/v2/moderation/member", query={"local_id": local_id}
            ),
        )

    async def member_action(self, input: Payload) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request("POST", "/v2/moderation/member", body=input),
        )

    async def cases(
        self, state: str | None = None, offset: int | None = None
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "GET", "/v2/moderation/cases", query={"state": state, "offset": offset}
            ),
        )

    async def evidence(self, case_id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "POST", f"/v2/moderation/cases/{_segment(str(case_id))}/evidence"
            ),
        )

    async def material(self, case_id: str, item_id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "POST",
                f"/v2/moderation/cases/{_segment(str(case_id))}/materials/{_segment(str(item_id))}",
            ),
        )

    async def context(self, case_id: str, item_id: str, reason: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "POST",
                f"/v2/moderation/cases/{_segment(str(case_id))}/materials/{_segment(str(item_id))}/context",
                body={"reason": reason},
            ),
        )

    async def act(self, input: Payload) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request("POST", "/v2/moderation/actions", body=input),
        )

    async def report_item(self, input: Payload) -> dict[str, Any]:
        return cast(
            dict[str, Any], await self._request("POST", "/v2/reports", body=input)
        )

    async def block(self, sender: str, to: str, erase: bool = False) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "POST", "/v2/blocks", body={"from": sender, "to": to, "erase": erase}
            ),
        )

    async def report(
        self, sender: str, to: str, reason: str, comment: str = ""
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "POST",
                "/v2/reports",
                body={"from": sender, "to": to, "reason": reason, "comment": comment},
            ),
        )


class AsyncPhotos:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def dispute(self, id: str) -> models.PhotoCheck:
        """Request manual review at the user’s request."""
        return cast(
            models.PhotoCheck,
            await self._request(
                "POST", f"/v2/photo-checks/{_segment(str(id))}/dispute"
            ),
        )

    async def create_check(
        self, ref: str, lang: str, return_url: str, photos: Sequence[Payload]
    ) -> models.PhotoCheck:
        return cast(
            models.PhotoCheck,
            await self._request(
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

    async def get_check(self, id: str) -> models.PhotoCheck:
        return cast(
            models.PhotoCheck,
            await self._request("GET", f"/v2/photo-checks/{_segment(id)}"),
        )

    async def browse(
        self, viewer: str, peer: str, key: str, size: str | None = None
    ) -> Photo:
        return cast(
            Photo,
            await self._request(
                "GET",
                f"/v2/members/{_segment(viewer)}/photos/{_segment(peer)}/{_segment(key)}",
                query={"size": size},
            ),
        )


class AsyncCommerce:
    async def send_superlike(self, like: Payload, action_ref: str) -> models.LikeResult:
        """Send a paid superlike. A new decision requires a fresh reference."""
        if like.get("super") is not True:
            raise ValueError("Expected super: true")
        return cast(
            models.LikeResult,
            await self._request(
                "POST",
                "/v2/commerce/superlikes",
                body=like,
                headers={"X-Action-Ref": action_ref},
            ),
        )

    async def resolve_superlike(self, action_ref: str) -> models.SuperlikeResolution:
        """Finalize an uncertain send. Only cancelled authorizes a refund."""
        return cast(
            models.SuperlikeResolution,
            await self._request(
                "POST",
                "/v2/commerce/superlikes/resolve",
                body={},
                headers={"X-Action-Ref": action_ref},
            ),
        )

    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def catalog(
        self,
    ) -> dict[str, Any]:
        return cast(dict[str, Any], await self._request("GET", "/v2/commerce/catalog"))

    async def balance(
        self,
    ) -> dict[str, Any]:
        return cast(dict[str, Any], await self._request("GET", "/v2/commerce/balance"))

    async def quote(self, member: str, sku: str, quantity: int) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "POST",
                "/v2/commerce/quotes",
                body={"member": member, "sku": sku, "quantity": quantity},
            ),
        )

    async def order(self, quote_id: str, external_order_ref: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "POST",
                "/v2/commerce/orders",
                body={"quote_id": quote_id, "external_order_ref": external_order_ref},
            ),
        )

    async def grants(self, id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request("GET", f"/v2/members/{_segment(id)}/entitlements"),
        )

    async def incognito(self, id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request("GET", f"/v2/members/{_segment(id)}/incognito"),
        )

    async def set_incognito(self, id: str, enabled: bool) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "PUT",
                f"/v2/members/{_segment(id)}/incognito",
                body={"enabled": enabled},
            ),
        )

    async def boost(self, id: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request("GET", f"/v2/members/{_segment(id)}/boost"),
        )

    async def set_delivery(self, format: str, enabled: bool) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            await self._request(
                "PUT",
                "/v2/commerce/delivery",
                body={"format": format, "enabled": enabled},
            ),
        )


class AsyncMcp:
    def __init__(self, request: AsyncRequest) -> None:
        self._request = request

    async def demo(self, method: str, params: Payload | None = None) -> Any:
        request: dict[str, Any] = {"jsonrpc": "2.0", "id": 1, "method": method}
        if params is not None:
            request["params"] = params
        return await self._request(
            "POST",
            "/mcp/demo",
            body=request,
            headers={"Accept": "application/json, text/event-stream"},
        )

    async def call(self, method: str, params: Payload | None = None) -> Any:
        return await self._request(
            "POST",
            "/mcp",
            body={
                "jsonrpc": "2.0",
                "id": 1,
                "method": method,
                **({"params": params} if params is not None else {}),
            },
        )


class AsyncClient:
    def __init__(
        self,
        api_key: str = "",
        *,
        origin: str = "https://api.pereval.dating",
        commerce_key: str = "",
        mcp_key: str = "",
        webhook_secret: str = "",
        timeout: float = 20,
        transport: AsyncSender | httpx.AsyncBaseTransport | None = None,
        middleware: Sequence[AsyncMiddleware] = (),
        logger: Logger | AsyncLogger | None = None,
    ):
        if timeout <= 0:
            raise ValueError("Invalid timeout")
        self._protocol = Protocol(api_key, origin, commerce_key, mcp_key)
        self.webhooks = Webhooks(webhook_secret)
        self._logger = logger
        self._timeout = timeout
        self._closed = False
        self._http: Any = None
        self._send: AsyncSender
        if callable(transport):
            self._send = transport
        else:
            try:
                import httpx
            except ImportError:
                if transport is not None:
                    raise
                self._send = async_stdlib_transport
            else:
                self._http = httpx.AsyncClient(timeout=timeout, transport=transport)
                self._send = async_httpx_transport(self._http)
        for layer in reversed(middleware):
            self._send = layer(self._send)
        self.health = AsyncHealth(self._request)
        self.capabilities = AsyncCapabilities(self._request)
        self.languages = AsyncLanguages(self._request)
        self.attributes = AsyncAttributes(self._request)
        self.actions = AsyncActions(self._request)
        self.audience = AsyncAudience(self._request)
        self.exchange = AsyncExchange(self._request)
        self.reactions = AsyncReactions(self._request)
        self.members = AsyncMembers(self._request)
        self.feed = AsyncFeed(self._request)
        self.likes = AsyncLikes(self._request)
        self.matches = AsyncMatches(self._request)
        self.messages = AsyncMessages(self._request)
        self.events = AsyncEvents(self._request)
        self.moderation = AsyncModeration(self._request)
        self.photos = AsyncPhotos(self._request)
        self.commerce = AsyncCommerce(self._request)
        self.mcp = AsyncMcp(self._request)
        self.integration = AsyncIntegration(self._request)
        self.media = AsyncMedia(self._request)

    async def _request(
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
            response = await self._send(request)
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
                    pending = self._logger(entry)
                    if isawaitable(pending):
                        await pending
                except Exception:
                    pass

    async def aclose(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._http is not None:
            await self._http.aclose()

    async def __aenter__(self) -> AsyncClient:
        return self

    async def __aexit__(
        self,
        typ: type[BaseException] | None,
        value: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        await self.aclose()

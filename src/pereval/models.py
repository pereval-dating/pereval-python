"""Wire types for the Pereval partner API, OpenAPI 2.5.0."""

from typing import Any, Literal, TypedDict

from typing_extensions import NotRequired

Video = TypedDict("Video", {"url": str, "poster": str})

VerificationStatus = Literal[
    "accepted", "none", "no_photos", "partner_not_approved", "photos_changed"
]

Flags = list[Literal["link", "phone", "messenger", "money", "mass_text"]]

ProfilePartner = TypedDict(
    "ProfilePartner", {"id": NotRequired[str], "name": NotRequired[str]}
)

ProfileSuperLike = TypedDict(
    "ProfileSuperLike",
    {
        "message": NotRequired[str],
        "message_original": NotRequired[str],
        "translated": NotRequired[bool],
        "lang": NotRequired[str],
        "flags": NotRequired[Flags],
    },
)

NoteVisibility = Literal["before_match", "after_match", "unsupported", "unknown"]
ReactionSetting = TypedDict(
    "ReactionSetting", {"enabled": NotRequired[bool], "send_enabled": NotRequired[bool]}
)
SuperlikeSetting = TypedDict(
    "SuperlikeSetting",
    {
        "enabled": NotRequired[bool],
        "send_enabled": NotRequired[bool],
        "message_visibility": NotRequired[NoteVisibility],
    },
)
ActionSettings = TypedDict(
    "ActionSettings",
    {
        "likes": NotRequired[ReactionSetting],
        "superlikes": NotRequired[SuperlikeSetting],
    },
)
MemberActions = TypedDict(
    "MemberActions", {"network_id": str, "revision": int, "actions": ActionSettings}
)
PairLike = TypedDict("PairLike", {"enabled": bool})
PairSuperlike = TypedDict(
    "PairSuperlike", {"enabled": bool, "message_visibility": NoteVisibility}
)
PairActions = TypedDict("PairActions", {"like": PairLike, "superlike": PairSuperlike})
LikeInput = TypedDict(
    "LikeInput",
    {
        "local_id": str | int,
        "network_id": str,
        "super": NotRequired[bool],
        "message": NotRequired[str],
        "require_message_visibility": NotRequired[
            Literal["before_match", "after_match"]
        ],
    },
)
AppliedSuperlike = TypedDict(
    "AppliedSuperlike",
    {"status": Literal["applied"], "matched": bool, "match_id": NotRequired[str]},
)
CancelledSuperlike = TypedDict("CancelledSuperlike", {"status": Literal["cancelled"]})
SuperlikeResolution = AppliedSuperlike | CancelledSuperlike

Profile = TypedDict(
    "Profile",
    {
        "actions": NotRequired[PairActions],
        "photo_paths": NotRequired[list[str]],
        "avatar_path": NotRequired[str],
        "verified_photo_indexes": NotRequired[list[int]],
        "liked_you": NotRequired[bool],
        "network_id": str,
        "partner": ProfilePartner,
        "display_name": str,
        "age": int,
        "gender": Literal["male", "female"],
        "city": str,
        "country": NotRequired[str],
        "distance_km": NotRequired[int],
        "languages": list[str],
        "bio": str,
        "bio_original": NotRequired[str],
        "bio_translated": bool,
        "photos": list[str],
        "videos": NotRequired[list[Video]],
        "photo_verified": bool,
        "verified_by": NotRequired[Literal["partner"]],
        "verification_source": NotRequired[Literal["partner", "pereval"]],
        "intents": list[str],
        "height_cm": NotRequired[int],
        "super_like": NotRequired[ProfileSuperLike],
    },
)

Message = TypedDict(
    "Message",
    {
        "message_id": NotRequired[str],
        "match_id": NotRequired[str],
        "outgoing": NotRequired[bool],
        "reply_to": NotRequired[str],
        "has_photo": NotRequired[bool],
        "voice_duration_ms": NotRequired[int],
        "video_duration_ms": NotRequired[int],
        "liked": NotRequired[bool],
        "like_version": NotRequired[int],
        "id": str,
        "from": str,
        "client_message_id": NotRequired[str],
        "text": str,
        "text_original": NotRequired[str],
        "translated": bool,
        "lang": str,
        "created_at": str,
        "suspicious": NotRequired[bool],
        "flags": NotRequired[Flags],
        "read_at": NotRequired[str],
    },
)

CheckedPhoto = TypedDict(
    "CheckedPhoto",
    {
        "id": str,
        "url": str,
        "comparisons_remaining": NotRequired[int],
        "verdict": NotRequired[Literal["match", "no_match", "unsure", "no_face"]],
    },
)

PhotoCheck = TypedDict(
    "PhotoCheck",
    {
        "id": str,
        "ref": str,
        "url": NotRequired[str],
        "status": Literal[
            "created", "passed", "partial", "failed", "disputed", "resolved", "expired"
        ],
        "reason": NotRequired[
            Literal["no_match", "no_face", "many_faces", "no_gesture", "virtual_camera"]
        ],
        "attempts": int,
        "expires_at": str,
        "checked_at": NotRequired[str],
        "dispute_until": NotRequired[str],
        "disputed_at": NotRequired[str],
        "decided_at": NotRequired[str],
        "note": NotRequired[str],
        "photos": list[CheckedPhoto],
        "created_at": str,
    },
)

EventEnvelope = TypedDict(
    "EventEnvelope",
    {
        "id": str,
        "local_id": NotRequired[str],
        "type": str,
        "created_at": str,
        "data": dict[str, Any],
    },
)

MemberInputConsent = TypedDict(
    "MemberInputConsent",
    {
        "network": bool,
        "cross_language": NotRequired[bool],
        "world": NotRequired[bool],
        "given_at": NotRequired[str],
        "text_version": NotRequired[str],
    },
)

MemberInputCity = TypedDict(
    "MemberInputCity",
    {
        "name": NotRequired[str],
        "country": NotRequired[str],
        "lat": NotRequired[float],
        "lon": NotRequired[float],
    },
)

MemberInputVerification = TypedDict(
    "MemberInputVerification",
    {
        "method": NotRequired[
            Literal["selfie", "video", "liveness", "document", "in_person", "other"]
        ],
        "provider": NotRequired[str],
        "verified_at": NotRequired[str],
        "check_id": NotRequired[str],
    },
)

MemberInput = TypedDict(
    "MemberInput",
    {
        "consent": MemberInputConsent,
        "display_name": str,
        "birth_year": NotRequired[int],
        "birth_date": NotRequired[str],
        "updated_at": NotRequired[str],
        "preferred_genders": NotRequired[list[Literal["male", "female"]]],
        "recreate": NotRequired[bool],
        "deletion_id": NotRequired[str],
        "share_read_receipts": NotRequired[bool],
        "gender": Literal["male", "female"],
        "age_min": NotRequired[int],
        "age_max": NotRequired[int],
        "languages": list[str],
        "city": NotRequired[MemberInputCity],
        "bio": NotRequired[str],
        "photos": list[str],
        "videos": NotRequired[list[Video]],
        "photo_verified": NotRequired[bool],
        "verification": NotRequired[MemberInputVerification],
        "intents": NotRequired[list[Literal["serious", "casual", "friendship"]]],
        "last_active_at": NotRequired[str],
        "height_cm": NotRequired[int],
        "show_distance": NotRequired[bool],
    },
)

Capabilities = TypedDict(
    "Capabilities",
    {
        "world_countries": NotRequired[bool],
        "audience_geography": NotRequired[bool],
        "pair_actions": NotRequired[bool],
        "commerce_superlikes": NotRequired[bool],
        "chat_photos": NotRequired[bool],
        "chat_voice": NotRequired[bool],
        "chat_video_notes": NotRequired[bool],
        "protocol_version": str,
        "gender_preferences": NotRequired[bool],
        "partner_exchange": NotRequired[bool],
        "profile_attributes": NotRequired[bool],
        "attribute_mappings": NotRequired[bool],
        "attribute_search": NotRequired[bool],
        "attribute_audience": NotRequired[bool],
        "photo_proof": NotRequired[bool],
        "mode": Literal["sandbox", "live"],
        "commerce_enabled": bool,
        "commerce_live_zero_only": bool,
        "commerce_pilot": bool,
        "client_message_id": bool,
        "videos": bool,
        "photo_checks": bool,
        "profile_moderation": bool,
    },
)

LanguageList = TypedDict("LanguageList", {"translated": list[str]})

MemberResult = TypedDict(
    "MemberResult",
    {
        "resume_required": NotRequired[bool],
        "ignored": NotRequired[bool],
        "network_id": str,
        "photo_verified": NotRequired[bool],
        "verification": NotRequired[VerificationStatus],
    },
)

BatchMemberError = TypedDict(
    "BatchMemberError",
    {
        "field": NotRequired[str],
        "reason": NotRequired[str],
        "deletion_id": NotRequired[str],
        "code": NotRequired[
            Literal[
                "invalid",
                "location_change_limited",
                "member_deleted",
                "stale_registration",
                "platform_paused",
            ]
        ],
        "message": NotRequired[str],
    },
)

BatchMemberResult = TypedDict(
    "BatchMemberResult",
    {
        "resume_required": NotRequired[bool],
        "ignored": NotRequired[bool],
        "local_id": NotRequired[str],
        "external_id": str,
        "network_id": NotRequired[str],
        "photo_verified": NotRequired[bool],
        "verification": NotRequired[VerificationStatus],
        "error": NotRequired[BatchMemberError],
    },
)

BatchResult = TypedDict("BatchResult", {"items": list[BatchMemberResult]})

ActivityResult = TypedDict("ActivityResult", {"updated": NotRequired[int]})

FeedPage = TypedDict(
    "FeedPage",
    {
        "items": list[Profile],
        "remaining_today": int,
        "next_cursor": NotRequired[str],
        "refresh_cursor": NotRequired[str],
        "restarted": NotRequired[bool],
    },
)

LikeResult = TypedDict("LikeResult", {"matched": bool, "match_id": NotRequired[str]})

IncomingLike = TypedDict(
    "IncomingLike", {"from": Profile, "liked_at": str, "super": NotRequired[bool]}
)

LikePage = TypedDict(
    "LikePage",
    {
        "items": list[IncomingLike],
        "next_cursor": NotRequired[str],
        "total": NotRequired[int],
    },
)

Match = TypedDict(
    "Match",
    {
        "unread_count": NotRequired[int],
        "last_message": NotRequired[Message | None],
        "match_id": str,
        "created_at": str,
        "with": Profile,
        "frozen": NotRequired[bool],
        "freeze_reason": NotRequired[
            Literal["account_deleting", "suspended", "partner_suspended"]
        ],
    },
)

MatchPage = TypedDict(
    "MatchPage", {"items": list[Match], "next_cursor": NotRequired[str]}
)

MessagePage = TypedDict(
    "MessagePage",
    {
        "items": list[Message],
        "next_cursor": NotRequired[str],
        "match": NotRequired[Match | None],
        "capabilities": NotRequired["MatchCapabilities"],
    },
)

PolledEvent = TypedDict(
    "PolledEvent",
    {
        "seq": int,
        "local_id": NotRequired[str],
        "id": str,
        "type": str,
        "created_at": str,
        "data": dict[str, Any],
    },
)

EventPage = TypedDict("EventPage", {"items": list[PolledEvent], "next_after": int})

IntegrationUpdate = TypedDict(
    "IntegrationUpdate",
    {
        "likes": NotRequired[ReactionSetting],
        "superlikes": NotRequired[SuperlikeSetting],
        "integration_protocol_version": NotRequired[str | None],
        "capabilities": NotRequired[dict[str, bool]],
    },
)
Integration = TypedDict(
    "Integration",
    {
        "likes": NotRequired[ReactionSetting],
        "superlikes": NotRequired[SuperlikeSetting],
        "integration_protocol_version": str | None,
        "capabilities": dict[str, bool],
    },
)
MatchCapabilities = TypedDict(
    "MatchCapabilities",
    {
        "can_send_text": NotRequired[bool],
        "can_reply": NotRequired[bool],
        "can_like_message": NotRequired[bool],
        "can_receive_read_receipts": NotRequired[bool],
        "can_send_photo": bool,
        "can_send_voice": bool,
        "can_send_video_note": bool,
    },
)
PhotoMessageInput = TypedDict(
    "PhotoMessageInput",
    {
        "from": str,
        "client_message_id": str,
        "photo_jpeg": str,
        "text": NotRequired[str],
        "reply_to": NotRequired[str],
    },
)
VoiceMessageInput = TypedDict(
    "VoiceMessageInput",
    {
        "from": str,
        "client_message_id": str,
        "audio": str,
        "reply_to": NotRequired[str],
    },
)
VideoNoteInput = TypedDict(
    "VideoNoteInput",
    {
        "from": str,
        "client_message_id": str,
        "video": str,
        "reply_to": NotRequired[str],
    },
)

AttributeValue = str | list[str] | int | float | bool
AttributeLabel = dict[str, str]
AttributeUses = list[Literal["display", "search", "audience"]]

ReactionOperation = TypedDict(
    "ReactionOperation",
    {
        "operation_id": str,
        "local_id": str,
        "network_id": str,
        "decision": Literal["like", "pass"],
    },
)

ExchangeWrite = TypedDict(
    "ExchangeWrite",
    {
        "revision": int,
        "mode": Literal["all", "selected"],
        "partner_ids": list[str],
        "confirm_close": NotRequired[bool],
    },
)

PhotoCounts = TypedDict(
    "PhotoCounts",
    {
        "approved": int,
        "pending": int,
        "rejected": int,
    },
)

UnavailableMedium = TypedDict(
    "UnavailableMedium",
    {
        "type": Literal["photo", "video", "poster"],
        "position": int,
    },
)

ExcludedMaterial = TypedDict(
    "ExcludedMaterial",
    {
        "type": Literal["bio", "photo", "video", "poster"],
        "position": NotRequired[int],
        "reason": str,
    },
)

RejectedMedium = TypedDict(
    "RejectedMedium",
    {
        "type": Literal["photo", "video", "poster"],
        "position": int,
        "url": str,
        "reason": str,
    },
)

CoverReason = Literal[
    "cover_no_face", "cover_multiple_faces", "cover_too_small", "cover_invalid"
]

# Position counts submitted photos from one, excluding video. Check both this
# position and the URL before showing an optional suggestion to its owner.
CoverAdvice = TypedDict(
    "CoverAdvice", {"reason": CoverReason, "position": int, "url": str}
)

# Polling and signed webhooks use the same member.rejected data shape.
MemberRejected = TypedDict(
    "MemberRejected",
    {
        "member": str,
        "reason": CoverReason
        | Literal[
            "photo_nudity",
            "offensive_text",
            "contact_info",
            "photo_unavailable",
            "video_invalid",
            "video_too_long",
            "video_unavailable",
            "video_nudity",
        ],
        "materials": NotRequired[list[ExcludedMaterial]],
        "photo": NotRequired[str],
        "video": NotRequired[str],
    },
)


MemberStatus = TypedDict(
    "MemberStatus",
    {
        "network_id": str,
        "network": bool,
        "moderation": Literal["pending", "ok", "rejected"],
        "reason": NotRequired[str],
        "rechecking": NotRequired[bool],
        "visible": bool,
        "reasons": list[str],
        "photos": PhotoCounts,
        "unavailable_media": NotRequired[list[UnavailableMedium]],
        "retry_at": NotRequired[str],
        "excluded_materials": NotRequired[list[ExcludedMaterial]],
        "rejected_media": list[RejectedMedium],
        "cover_advice": NotRequired[CoverAdvice],
    },
)

MemberCounters = TypedDict(
    "MemberCounters",
    {
        "incoming_likes": int,
        "unread_messages": NotRequired[int],
        "unread_chats": NotRequired[int],
    },
)

MemberSummary = TypedDict(
    "MemberSummary",
    {
        "local_id": str,
        "network_id": NotRequired[str],
        "updated_at": NotRequired[str],
        "network": NotRequired[bool],
        "visible": NotRequired[bool],
        "deleted": NotRequired[Literal[True]],
        "deleted_at": NotRequired[str],
    },
)

MemberSummaries = TypedDict(
    "MemberSummaries",
    {
        "next_cursor": NotRequired[str],
        "sync_at": NotRequired[str],
        "items": list[MemberSummary],
    },
)

DisplayAttribute = TypedDict(
    "DisplayAttribute",
    {
        "field": str,
        "version": int,
        "type": str,
        "locale": str,
        "label": str,
        "display": list[str],
    },
)


class AttributeProfile(Profile):
    can_like: NotRequired[bool]
    attributes: list[DisplayAttribute]


AttributeFeedPage = TypedDict(
    "AttributeFeedPage",
    {
        "items": list[AttributeProfile],
        "remaining_today": int,
        "next_cursor": NotRequired[str],
        "refresh_cursor": NotRequired[str],
        "restarted": NotRequired[bool],
    },
)

ReactionReceipt = TypedDict(
    "ReactionReceipt",
    {
        "operation_id": str,
        "request_hash": str,
        "decision": Literal["like", "pass"],
        "outcome": Literal["confirmed", "rejected"],
        "matched": bool,
        "match_id": NotRequired[str],
    },
)

ExchangeSettings = TypedDict(
    "ExchangeSettings",
    {
        "partner_id": str,
        "revision": int,
        "mode": Literal["all", "selected"],
        "partner_ids": list[str],
    },
)

AttributeDefinition = TypedDict(
    "AttributeDefinition",
    {
        "key": str,
        "type": Literal["boolean", "number"],
        "label": AttributeLabel,
        "unit": NotRequired[str],
    },
)

AttributeDefinitions = TypedDict(
    "AttributeDefinitions",
    {
        "definitions": list[AttributeDefinition],
    },
)

MappingRef = TypedDict(
    "MappingRef",
    {
        "field": str,
        "version": int,
    },
)

MappingLocal = TypedDict(
    "MappingLocal",
    {
        "field": str,
        "version": int,
        "option": NotRequired[str],
    },
)

MappingSource = TypedDict(
    "MappingSource",
    {
        "partner_id": str,
        "field": str,
        "version": int,
    },
)

MappingBinding = TypedDict(
    "MappingBinding",
    {
        "field": str,
        "version": int,
        "definition": str,
        "values": NotRequired[dict[str, Literal["true", "false"]]],
    },
)

AttributeOption = TypedDict(
    "AttributeOption",
    {
        "key": str,
        "label": AttributeLabel,
    },
)

CatalogField = TypedDict(
    "CatalogField",
    {
        "key": str,
        "version": int,
        "type": Literal["single", "multi", "boolean", "number", "text"],
        "label": AttributeLabel,
        "allowed_uses": NotRequired[AttributeUses],
        "unit": NotRequired[str],
        "min": NotRequired[float],
        "max": NotRequired[float],
        "options": NotRequired[list[AttributeOption]],
    },
)

CatalogPartner = TypedDict(
    "CatalogPartner",
    {
        "partner_id": str,
        "name": str,
    },
)

SourceCatalog = TypedDict(
    "SourceCatalog",
    {
        "partner_id": str,
        "name": str,
        "fields": list[CatalogField],
        "bindings": list[MappingBinding],
    },
)

MappingCatalogs = TypedDict(
    "MappingCatalogs",
    {
        "partner_id": str,
        "fields": list[CatalogField],
        "partners": list[CatalogPartner],
        "source": NotRequired[SourceCatalog],
    },
)

MappingRule = TypedDict(
    "MappingRule",
    {
        "local": MappingLocal,
        "source": MappingSource,
        "accept": NotRequired[list[str]],
        "reject": NotRequired[list[str]],
        "min": NotRequired[float],
        "max": NotRequired[float],
    },
)

MappingConfig = TypedDict(
    "MappingConfig",
    {
        "revision": int,
        "published": list[MappingRef],
        "bindings": list[MappingBinding],
        "rules": list[MappingRule],
    },
)

MappingWarning = TypedDict(
    "MappingWarning",
    {
        "section": Literal["published", "bindings", "rules"],
        "index": int,
    },
)

MappingSettings = TypedDict(
    "MappingSettings",
    {
        "config": MappingConfig,
        "warnings": list[MappingWarning],
    },
)

MappingPreview = TypedDict(
    "MappingPreview",
    {
        "local": MappingLocal,
        "source": MappingSource,
        "value": AttributeValue | None,
        "min": NotRequired[float],
        "max": NotRequired[float],
        "draft": NotRequired[MappingConfig],
    },
)

MappingResult = TypedDict(
    "MappingResult",
    {
        "result": Literal["match", "no_match", "unknown"],
        "reason": Literal["direct", "shared", "missing", "unmapped", "units"],
        "converted_value": NotRequired[float],
    },
)

AttributeRange = TypedDict(
    "AttributeRange",
    {
        "min": NotRequired[float],
        "max": NotRequired[float],
    },
)

AttributeCondition = TypedDict(
    "AttributeCondition",
    {
        "field": str,
        "version": int,
        "unknown": Literal["exclude", "include"],
        "any_of": NotRequired[list[str]],
        "all_of": NotRequired[list[str]],
        "equals": NotRequired[bool],
        "range": NotRequired[AttributeRange],
    },
)

AudienceRule = TypedDict(
    "AudienceRule",
    {
        "member_countries": NotRequired[list[str]],
        "same_country": NotRequired[bool],
        "mode": Literal["strict", "invite", "view_only"],
        "until": Literal["match", "conversation", "continuous"],
        "verified_photo": NotRequired[Literal[True]],
        "photo_proof": NotRequired[Literal["pereval", "pereval_cover"]],
        "countries": NotRequired[list[str]],
        "genders": NotRequired[list[Literal["male", "female"]]],
        "owner_first": NotRequired[Literal[True]],
        "condition": NotRequired[AttributeCondition],
    },
)

AudienceWrite = TypedDict(
    "AudienceWrite",
    {
        "network_id": NotRequired[str],
        "revision": int,
        "confirm": Literal[True],
        "confirm_photo_proof": NotRequired[bool],
        "pause_supported": NotRequired[bool],
        "mapping_token": NotRequired[str],
        "rules": list[AudienceRule],
    },
)

Audience = TypedDict(
    "Audience",
    {
        "network_id": NotRequired[str],
        "revision": int,
        "rules": list[AudienceRule],
        "pause_supported": bool,
        "mapping_token": str,
        "needs_review": bool,
    },
)

AttributeField = TypedDict(
    "AttributeField",
    {
        "key": str,
        "version": int,
        "type": Literal["single", "multi", "number", "boolean", "text"],
        "label": AttributeLabel,
        "allowed_uses": AttributeUses,
        "unit": NotRequired[str],
        "min": NotRequired[float],
        "max": NotRequired[float],
        "options": NotRequired[list[AttributeOption]],
    },
)

AttributeCatalog = TypedDict(
    "AttributeCatalog",
    {
        "revision": int,
        "fields": list[AttributeField],
    },
)

AttributeAnswer = TypedDict(
    "AttributeAnswer",
    {
        "field": str,
        "version": int,
        "uses": AttributeUses,
        "value": AttributeValue,
    },
)

AttributeAnswers = TypedDict(
    "AttributeAnswers",
    {
        "network_id": str,
        "revision": int,
        "answers": list[AttributeAnswer],
    },
)

AttributeFeedRequest = TypedDict(
    "AttributeFeedRequest",
    {
        "countries": NotRequired[list[str]],
        "locale": NotRequired[str],
        "cursor": NotRequired[str],
        "limit": NotRequired[int],
        "scope": NotRequired[Literal["nearby", "world"]],
        "radius_km": NotRequired[int],
        "lat": NotRequired[float],
        "lon": NotRequired[float],
        "city": NotRequired[str],
        "country": NotRequired[str],
        "age_min": NotRequired[int],
        "age_max": NotRequired[int],
        "gender": NotRequired[Literal["male", "female"]],
        "language": NotRequired[str],
        "verified_only": NotRequired[bool],
        "background": NotRequired[bool],
        "include_view_only": NotRequired[bool],
        "conditions": NotRequired[list[AttributeCondition]],
    },
)

MatchDetails = TypedDict(
    "MatchDetails",
    {
        "match_id": str,
        "created_at": str,
        "with": Profile,
        "frozen": bool,
        "freeze_reason": NotRequired[
            Literal["account_deleting", "suspended", "partner_suspended"]
        ],
        "unread_count": NotRequired[int],
        "last_message": NotRequired[Message | None],
    },
)

IncomingLikeResult = TypedDict(
    "IncomingLikeResult",
    {
        "from": NotRequired[Profile],
        "liked_at": NotRequired[str],
        "super": NotRequired[bool],
        "match_id": NotRequired[str],
    },
)

MemberFilters = TypedDict(
    "MemberFilters",
    {
        "limit": NotRequired[int],
        "network": NotRequired[bool],
        "since": NotRequired[str],
        "cursor": NotRequired[str],
    },
)

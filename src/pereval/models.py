"""Wire types for the Pereval partner API, protocol 1.4."""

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

Profile = TypedDict(
    "Profile",
    {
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
        "intents": list[str],
        "height_cm": NotRequired[int],
        "super_like": NotRequired[ProfileSuperLike],
    },
)

Message = TypedDict(
    "Message",
    {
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
    "EventEnvelope", {"id": str, "type": str, "created_at": str, "data": dict[str, Any]}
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
        "chat_photos": NotRequired[bool],
        "chat_voice": NotRequired[bool],
        "chat_video_notes": NotRequired[bool],
        "protocol_version": str,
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
        "network_id": str,
        "photo_verified": NotRequired[bool],
        "verification": NotRequired[VerificationStatus],
    },
)

BatchMemberError = TypedDict(
    "BatchMemberError",
    {
        "code": NotRequired[Literal["invalid", "location_change_limited"]],
        "message": NotRequired[str],
    },
)

BatchMemberResult = TypedDict(
    "BatchMemberResult",
    {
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
    {"items": list[Profile], "remaining_today": int, "next_cursor": NotRequired[str]},
)

LikeResult = TypedDict("LikeResult", {"matched": bool, "match_id": NotRequired[str]})

IncomingLike = TypedDict("IncomingLike", {"from": Profile, "liked_at": str})

LikePage = TypedDict("LikePage", {"items": list[IncomingLike]})

Match = TypedDict(
    "Match",
    {
        "match_id": str,
        "created_at": str,
        "with": Profile,
        "frozen": NotRequired[bool],
        "freeze_reason": NotRequired[
            Literal["account_deleting", "suspended", "partner_suspended"]
        ],
    },
)

MatchPage = TypedDict("MatchPage", {"items": list[Match]})

MessagePage = TypedDict("MessagePage", {"items": list[Message]})

PolledEvent = TypedDict(
    "PolledEvent",
    {"seq": int, "id": str, "type": str, "created_at": str, "data": dict[str, Any]},
)

EventPage = TypedDict("EventPage", {"items": list[PolledEvent], "next_after": int})

IntegrationUpdate = TypedDict(
    "IntegrationUpdate",
    {
        "integration_protocol_version": NotRequired[str | None],
        "capabilities": NotRequired[dict[str, bool]],
    },
)
Integration = TypedDict(
    "Integration",
    {"integration_protocol_version": str | None, "capabilities": dict[str, bool]},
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

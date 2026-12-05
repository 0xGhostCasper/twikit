"""User.from_data reads both X user shapes: with ``legacy`` and without it.

Both payloads are UserByScreenName(elonmusk) results captured on 2026-10-07 with
one account: the first with twikit's static queryId/features, the second with
the web app's live ones (no ``legacy`` block; fields moved to per-topic blocks).
"""

from twikit.user import User

LEGACY_SHAPE = {
    "rest_id": "44196397",
    "is_blue_verified": True,
    "core": {"created_at": "Tue Jun 02 20:12:29 +0000 2009", "name": "Elon Musk", "screen_name": "elonmusk"},
    "avatar": {"image_url": "https://pbs.twimg.com/profile_images/2103567689515954176/aR-Kjpp4_normal.jpg"},
    "location": {"location": ""},
    "privacy": {"protected": False},
    "verification": {"verified": False},
    "dm_permissions": {"can_dm": False},
    "media_permissions": {"can_media_tag": False},
    "profile_bio": {"description": "https://t.co/ZdBx5WABYx"},
    "relationship_perspectives": {"blocked_by": False, "blocking": False, "followed_by": False, "following": True, "muting": False},
    "legacy": {
        "default_profile": False,
        "default_profile_image": False,
        "description": "https://t.co/ZdBx5WABYx",
        "entities": {"description": {"urls": [{"display_url": "Terafab.AI", "expanded_url": "http://Terafab.AI", "indices": [0, 23], "url": "https://t.co/ZdBx5WABYx"}]}},
        "fast_followers_count": 0,
        "favourites_count": 250962,
        "follow_request_sent": False,
        "followers_count": 241700433,
        "friends_count": 1415,
        "has_custom_timelines": True,
        "is_translator": False,
        "listed_count": 170826,
        "media_count": 4729,
        "normal_followers_count": 241700433,
        "notifications": False,
        "pinned_tweet_ids_str": ["2107724314451878104"],
        "possibly_sensitive": False,
        "profile_banner_url": "https://pbs.twimg.com/profile_banners/44196397/1774145451",
        "profile_interstitial_type": "",
        "statuses_count": 109571,
        "translator_type": "none",
        "url": "",
        "want_retweets": True,
    },
}

NEW_SHAPE = {
    "rest_id": "44196397",
    "is_blue_verified": True,
    "possibly_sensitive": False,
    "core": {"created_at": "Tue Jun 02 20:12:29 +0000 2009", "name": "Elon Musk", "screen_name": "elonmusk"},
    "avatar": {"image_url": "https://pbs.twimg.com/profile_images/2103567689515954176/aR-Kjpp4_normal.jpg"},
    "banner": {"image_url": "https://pbs.twimg.com/profile_banners/44196397/1774145451"},
    "location": {"location": ""},
    "privacy": {"protected": False},
    "verification": {"verified": False},
    "media_permissions": {"can_media_tag": False},
    "action_counts": {"favorites_count": 250962},
    "notifications_settings": {"notifications_enabled": False},
    "pinned_items": {"tweet_ids_str": ["2107724314451878104"]},
    "profile_bio": {
        "description": "https://t.co/ZdBx5WABYx",
        "entities": {"description": {"urls": [{"display_url": "Terafab.AI", "expanded_url": "http://Terafab.AI", "indices": [0, 23], "url": "https://t.co/ZdBx5WABYx"}]}},
    },
    "profile_metadata": {"profile_interstitial_type": ""},
    "profile_translation": {"translator_type": "none"},
    "relationship_counts": {"followers": 241700433, "following": 1415},
    "relationship_perspectives": {"blocked_by": False, "blocking": False, "followed_by": False, "following": True, "live_following": False, "muting": False},
    "tweet_counts": {"media_tweets": 4729, "tweets": 109571},
    "website": {"url": ""},
}

SHARED_FIELDS = (
    "id", "created_at", "name", "screen_name", "profile_image_url", "profile_banner_url",
    "url", "location", "description", "description_urls", "pinned_tweet_ids",
    "is_blue_verified", "verified", "possibly_sensitive", "can_media_tag",
    "followers_count", "normal_followers_count", "following_count", "favourites_count",
    "media_count", "statuses_count", "translator_type", "protected",
    "notifications", "profile_interstitial_type", "following",
)


def test_new_shape_has_counts_and_profile():
    user = User.from_data(None, NEW_SHAPE)
    assert user.followers_count == 241700433
    assert user.following_count == 1415
    assert user.statuses_count == 109571
    assert user.media_count == 4729
    assert user.favourites_count == 250962
    assert user.description == "https://t.co/ZdBx5WABYx"
    assert user.description_urls[0]["expanded_url"] == "http://Terafab.AI"
    assert user.profile_banner_url.endswith("/1774145451")
    assert user.pinned_tweet_ids == ["2107724314451878104"]


def test_both_shapes_parse_the_same():
    old = User.from_data(None, LEGACY_SHAPE)
    new = User.from_data(None, NEW_SHAPE)
    for field in SHARED_FIELDS:
        assert getattr(old, field) == getattr(new, field), field


# v1.1 friends/list and followers/list user (SB-001193). build_user_data spreads
# the flat v1.1 keys to the top level, so ``location`` / ``url`` are strings there.
V11_LIST_USER = {
    "id": 3660707173,
    "id_str": "3660707173",
    "name": "cars",
    "screen_name": "carsyntaylorr",
    "location": "Vacaville, CA",
    "description": "hi",
    "url": "https://t.co/abc",
    "entities": {"url": {"urls": []}, "description": {"urls": []}},
    "protected": False,
    "followers_count": 120,
    "friends_count": 340,
    "listed_count": 0,
    "created_at": "Mon Sep 14 00:00:00 +0000 2015",
    "favourites_count": 5,
    "verified": False,
    "statuses_count": 42,
    "media_count": 3,
    "profile_image_url_https": "https://pbs.twimg.com/profile_images/1/a_normal.jpg",
    "status": {"id_str": "1", "text": "x"},
}


def test_v11_list_user_with_string_location() -> None:
    from twikit.utils import build_user_data

    user = User.from_data(None, build_user_data(V11_LIST_USER))
    assert user.id == "3660707173"
    assert user.screen_name == "carsyntaylorr"
    assert user.location == "Vacaville, CA"
    assert user.followers_count == 120
    assert user.following_count == 340


# UserByScreenName(NASA) as X answered it on 2026-12-04 with the web app's live
# feature switches: no ``legacy`` block at all. Verification moved to
# ``verification`` (with the badge kind), protection to ``privacy``, the link to
# ``website``; ``pinned_items`` is an empty object for an account with no pin.
# Counts and ids are illustrative; the block layout is the live one.
NASA_LIVE_SHAPE = {
    "__typename": "User",
    "rest_id": "11348282",
    "is_blue_verified": False,
    "core": {"created_at": "Wed Dec 19 20:20:32 +0000 2007", "name": "NASA", "screen_name": "NASA"},
    "avatar": {"image_url": "https://pbs.twimg.com/profile_images/1321163587679784960/0ZxKlEKB_normal.jpg"},
    "banner": {"image_url": "https://pbs.twimg.com/profile_banners/11348282/1764090233"},
    "location": {"location": "Pale Blue Dot"},
    "privacy": {"protected": False},
    "verification": {"verified": False, "verified_type": "Government"},
    "website": {"url": "https://t.co/9NkQJKAnuU"},
    "pinned_items": {},
    "profile_bio": {"description": "Exploring the universe and our home planet."},
    "relationship_counts": {"followers": 90000000, "following": 180},
    "tweet_counts": {"media_tweets": 30000, "tweets": 75000},
    "action_counts": {"favorites_count": 16000},
    "relationship_perspectives": {"following": False, "followed_by": False, "blocking": False, "blocked_by": False, "muting": False},
}


def test_live_shape_reads_the_verification_kind():
    user = User.from_data(None, NASA_LIVE_SHAPE)
    assert user.verified is False
    assert user.verified_type == "Government"
    assert user.protected is False
    assert user.url == "https://t.co/9NkQJKAnuU"
    assert user.pinned_tweet_ids == []
    assert user.screen_name == "NASA"
    assert user.followers_count == 90000000
    assert user.statuses_count == 75000


def test_legacy_verified_type_wins_over_the_new_block():
    data = {**NASA_LIVE_SHAPE, "legacy": {"verified_type": "Business"}}
    assert User.from_data(None, data).verified_type == "Business"


def test_no_verification_kind_is_none():
    assert User.from_data(None, NEW_SHAPE).verified_type is None
    assert User.from_data(None, LEGACY_SHAPE).verified_type is None


def test_fields_x_sends_in_neither_shape_are_unknown_not_zero():
    # listed_count, default_profile, ... only ever came in ``legacy``. Without it
    # X said nothing about them: None, not a made-up 0 / False.
    user = User.from_data(None, NASA_LIVE_SHAPE)
    for field in (
        "listed_count", "fast_followers_count", "default_profile", "default_profile_image",
        "has_custom_timelines", "is_translator", "want_retweets", "possibly_sensitive",
        "can_dm", "can_media_tag", "follow_request_sent", "notifications",
    ):
        assert getattr(user, field) is None, field
    # Fields the new shape does carry keep their values.
    assert user.favourites_count == 16000
    assert user.media_count == 30000
    assert user.following is False


def test_counts_missing_from_both_shapes_are_none():
    data = {k: v for k, v in NASA_LIVE_SHAPE.items() if k not in ("action_counts", "tweet_counts")}
    user = User.from_data(None, data)
    assert user.favourites_count is None
    assert user.media_count is None
    assert user.statuses_count == 0  # not optional for callers: kept as before


def test_legacy_shape_keeps_its_legacy_only_fields():
    user = User.from_data(None, LEGACY_SHAPE)
    assert user.listed_count == 170826
    assert user.default_profile is False
    assert user.has_custom_timelines is True
    assert user.want_retweets is True
    assert user.can_dm is False


def test_no_relationship_block_is_unknown():
    data = {k: v for k, v in NASA_LIVE_SHAPE.items() if k != "relationship_perspectives"}
    user = User.from_data(None, data)
    assert user.following is None
    assert user.blocked_by is None

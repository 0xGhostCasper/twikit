from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING, Literal

from .utils import timestamp_to_datetime

if TYPE_CHECKING:
    from httpx import Response

    from .client.client import Client
    from .message import Message
    from .tweet import Tweet
    from .utils import Result


@dataclass(eq=False, repr=False)
class AccountAbout:
    """
    Represents data returned from Twitter's "About this account" panel.

    Attributes
    ----------
    id : :class:`str` | None
        User rest id.
    screen_name : :class:`str` | None
        The username of the account.
    name : :class:`str` | None
        The display name of the account.
    account_based_in : :class:`str` | None
        Region Twitter believes the account is based in.
    location_accurate : :class:`bool` | None
        Whether the location is considered accurate.
    affiliate_username : :class:`str` | None
        Linked affiliate username, if present.
    source : :class:`str` | None
        How the account source was determined.
    username_changes : :class:`int` | None
        Number of username changes Twitter recorded.
    username_last_changed_at : :class:`int` | None
        Timestamp in milliseconds of the last username change.
    is_identity_verified : :class:`bool` | None
        Whether the account has identity verification.
    verified_since_msec : :class:`int` | None
        Timestamp in milliseconds since verification.
    """
    id: str | None = None
    rest_id: str | None = None
    screen_name: str | None = None
    name: str | None = None
    account_based_in: str | None = None
    location_accurate: bool | None = None
    affiliate_username: str | None = None
    source: str | None = None
    username_changes: int | None = None
    username_last_changed_at: int | None = None
    is_identity_verified: bool | None = None
    verified_since_msec: int | None = None

    @classmethod
    def from_data(cls, data: dict) -> AccountAbout:
        about = data.get('about_profile') or {}
        core = data.get('core') or {}
        verification = data.get('verification_info') or {}
        reason = verification.get('reason') or {}
        username_changes = about.get('username_changes') or {}

        rest_id = data.get('rest_id')
        return cls(
            id=rest_id,
            rest_id=rest_id,
            screen_name=core.get('screen_name'),
            name=core.get('name'),
            account_based_in=about.get('account_based_in'),
            location_accurate=about.get('location_accurate'),
            affiliate_username=about.get('affiliate_username'),
            source=about.get('source'),
            username_changes=_to_int(username_changes.get('count')),
            username_last_changed_at=_to_int(
                username_changes.get('last_changed_at_msec')
            ),
            is_identity_verified=verification.get('is_identity_verified'),
            verified_since_msec=_to_int(reason.get('verified_since_msec')),
        )

    def __repr__(self) -> str:
        return f'<AccountAbout id="{self.id}" screen_name="{self.screen_name}">'


def _to_int(value) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


@dataclass(eq=False, repr=False)
class User:
    """
    Attributes
    ----------
    id : :class:`str`
        The unique identifier of the user.
    created_at : :class:`str`
        The date and time when the user account was created.
    name : :class:`str`
        The user's name.
    screen_name : :class:`str`
        The user's screen name.
    profile_image_url : :class:`str`
        The URL of the user's profile image (HTTPS version).
    profile_banner_url : :class:`str`
        The URL of the user's profile banner.
    url : :class:`str`
        The user's URL.
    location : :class:`str`
        The user's location information.
    description : :class:`str`
        The user's profile description.
    description_urls : :class:`list`
        URLs found in the user's profile description.
    urls : :class:`list`
        URLs associated with the user.
    pinned_tweet_ids : :class:`str`
        The IDs of tweets that the user has pinned to their profile.
    is_blue_verified : :class:`bool`
        Indicates if the user is verified with a blue checkmark.
    verified : :class:`bool`
        Indicates if the user is verified.
    verified_type : :class:`str` | None
        The kind of verification X shows ('Government', 'Business'), if any.
    possibly_sensitive : :class:`bool`
        Indicates if the user's content may be sensitive.
    can_dm : :class:`bool`
        Indicates whether the user can receive direct messages.
    can_media_tag : :class:`bool`
        Indicates whether the user can be tagged in media.
    want_retweets : :class:`bool`
        Indicates if the user wants retweets.
    default_profile : :class:`bool`
        Indicates if the user has the default profile.
    default_profile_image : :class:`bool`
        Indicates if the user has the default profile image.
    has_custom_timelines : :class:`bool`
        Indicates if the user has custom timelines.
    followers_count : :class:`int`
        The count of followers.
    fast_followers_count : :class:`int`
        The count of fast followers.
    normal_followers_count : :class:`int`
        The count of normal followers.
    following_count : :class:`int`
        The count of users the user is following.
    favourites_count : :class:`int`
        The count of favorites or likes.
    listed_count : :class:`int`
        The count of lists the user is a member of.
    media_count : :class:`int`
        The count of media items associated with the user.
    statuses_count : :class:`int`
        The count of tweets.
    is_translator : :class:`bool`
        Indicates if the user is a translator.
    translator_type : :class:`str`
        The type of translator.
    withheld_in_countries : list[:class:`str`]
        Countries where the user's content is withheld.
    protected : :class:`bool`
        Indicates if the user's tweets are protected.
    profile_image_shape : :class:`str`
        The shape of the profile image ('Circle' or 'Square').
    creator_subscriptions_count : :class:`int`
        The count of creator subscriptions.
    professional : :class:`dict` | None
        Professional account info (category, professional_type).
    highlights_info : :class:`dict` | None
        Highlights info (can_highlight_tweets, highlighted_tweets).
    affiliates_highlighted_label : :class:`dict` | None
        Affiliate badge information.
    verification_info : :class:`dict` | None
        Detailed verification information.
    super_follow_eligible : :class:`bool`
        Whether the user is eligible for super follows.
    super_following : :class:`bool`
        Whether you are super following this user.
    super_followed_by : :class:`bool`
        Whether this user super follows you.
    follow_request_sent : :class:`bool`
        Whether a follow request has been sent.
    notifications : :class:`bool`
        Whether notifications are enabled for this user.
    profile_interstitial_type : :class:`str`
        The type of profile interstitial.
    following : :class:`bool`
        Whether you are following this user.
    followed_by : :class:`bool`
        Whether this user follows you.
    blocking : :class:`bool`
        Whether you are blocking this user.
    blocked_by : :class:`bool`
        Whether this user blocks you.
    muting : :class:`bool`
        Whether you are muting this user.
    """
    _client: Client = field(repr=False, compare=False)
    id: str = ''
    created_at: str = ''
    name: str = ''
    screen_name: str = ''
    profile_image_url: str = ''
    profile_banner_url: str | None = None
    url: str | None = None
    location: str = ''
    description: str = ''
    description_urls: list = field(default_factory=list)
    urls: list | None = None
    pinned_tweet_ids: list[str] = field(default_factory=list)
    is_blue_verified: bool = False
    verified: bool = False
    verified_type: str | None = None
    possibly_sensitive: bool | None = False
    can_dm: bool | None = False
    can_media_tag: bool | None = False
    want_retweets: bool | None = False
    default_profile: bool | None = False
    default_profile_image: bool | None = False
    has_custom_timelines: bool | None = False
    followers_count: int = 0
    fast_followers_count: int | None = 0
    normal_followers_count: int = 0
    following_count: int = 0
    favourites_count: int | None = 0
    listed_count: int | None = 0
    media_count: int | None = 0
    statuses_count: int = 0
    is_translator: bool | None = False
    translator_type: str = ''
    withheld_in_countries: list[str] = field(default_factory=list)
    protected: bool = False
    profile_image_shape: str = ''
    creator_subscriptions_count: int = 0
    professional: dict | None = None
    highlights_info: dict | None = None
    affiliates_highlighted_label: dict | None = None
    verification_info: dict | None = None
    super_follow_eligible: bool = False
    super_following: bool = False
    super_followed_by: bool = False
    follow_request_sent: bool | None = False
    notifications: bool | None = False
    profile_interstitial_type: str = ''
    following: bool | None = False
    followed_by: bool | None = False
    blocking: bool | None = False
    blocked_by: bool | None = False
    muting: bool | None = False

    @classmethod
    def from_data(cls, client: Client, data: dict) -> User:
        # X is moving user fields out of ``legacy`` into per-topic blocks
        # (``relationship_counts``, ``tweet_counts``, ``profile_bio``, ...). Requests
        # with the web app's current feature switches get the new shape with no
        # ``legacy`` at all; older ones still get ``legacy``. Read either.
        # v1.1 payloads (followers/list, friends/list via build_user_data) carry the
        # flat legacy keys at top level too, e.g. ``location`` is a str there, not
        # the new-shape ``{"location": ...}`` block. Ignore anything not a dict.
        def _block(d: dict, key: str) -> dict:
            value = d.get(key)
            return value if isinstance(value, dict) else {}

        legacy = _block(data, 'legacy')
        core = _block(data, 'core')
        avatar = _block(data, 'avatar')
        banner = _block(data, 'banner')
        location_data = _block(data, 'location')
        dm_perms = _block(data, 'dm_permissions')
        media_perms = _block(data, 'media_permissions')
        verification = _block(data, 'verification')
        privacy = _block(data, 'privacy')
        relationship = _block(data, 'relationship_perspectives')
        relationship_counts = _block(data, 'relationship_counts')
        tweet_counts = _block(data, 'tweet_counts')
        action_counts = _block(data, 'action_counts')
        profile_bio = _block(data, 'profile_bio')
        website = _block(data, 'website')
        pinned = _block(data, 'pinned_items')
        translation = _block(data, 'profile_translation')
        metadata = _block(data, 'profile_metadata')
        notifications = _block(data, 'notifications_settings')

        def pick(key: str, new_value, default):
            """``legacy[key]`` when X still sends it, else the new-shape value."""
            if key in legacy:
                return legacy[key]
            return default if new_value is None else new_value

        # A field X sends in neither shape is unknown, not zero or false: these
        # are None then (listed_count, default_profile, ... are legacy-only, and a
        # user object without ``legacy`` has no value for them). Counts and flags
        # X always sends in one shape or the other keep their 0/False default.
        def relation(key: str):
            """The viewer's relationship flag; None when X sent no relationship block."""
            return relationship.get(key, False) if relationship else None

        bio_entities = (
            legacy.get('entities') if 'description' in legacy
            else profile_bio.get('entities')
        ) or {}

        return cls(
            _client=client,
            id=data.get('rest_id', ''),
            created_at=legacy.get('created_at') or core.get('created_at', ''),
            name=legacy.get('name') or core.get('name', ''),
            screen_name=legacy.get('screen_name') or core.get('screen_name', ''),
            profile_image_url=(
                legacy.get('profile_image_url_https')
                or avatar.get('image_url', '')
            ),
            profile_banner_url=pick('profile_banner_url', banner.get('image_url'), None),
            url=pick('url', website.get('url'), None),
            location=pick('location', location_data.get('location'), ''),
            description=pick('description', profile_bio.get('description'), ''),
            description_urls=bio_entities.get('description', {}).get('urls', []),
            urls=legacy.get('entities', {}).get('url', {}).get('urls'),
            pinned_tweet_ids=pick('pinned_tweet_ids_str', pinned.get('tweet_ids_str'), []),
            is_blue_verified=data.get('is_blue_verified', False),
            verified=pick('verified', verification.get('verified'), False),
            verified_type=pick('verified_type', verification.get('verified_type'), None),
            possibly_sensitive=pick('possibly_sensitive', data.get('possibly_sensitive'), None),
            can_dm=pick('can_dm', dm_perms.get('can_dm'), None),
            can_media_tag=pick('can_media_tag', media_perms.get('can_media_tag'), None),
            want_retweets=legacy.get('want_retweets'),
            default_profile=legacy.get('default_profile'),
            default_profile_image=legacy.get('default_profile_image'),
            has_custom_timelines=legacy.get('has_custom_timelines'),
            followers_count=pick('followers_count', relationship_counts.get('followers'), 0),
            fast_followers_count=legacy.get('fast_followers_count'),
            normal_followers_count=pick('normal_followers_count', relationship_counts.get('followers'), 0),
            following_count=pick('friends_count', relationship_counts.get('following'), 0),
            favourites_count=pick('favourites_count', action_counts.get('favorites_count'), None),
            listed_count=legacy.get('listed_count'),
            media_count=pick('media_count', tweet_counts.get('media_tweets'), None),
            statuses_count=pick('statuses_count', tweet_counts.get('tweets'), 0),
            is_translator=legacy.get('is_translator'),
            translator_type=pick('translator_type', translation.get('translator_type'), ''),
            withheld_in_countries=legacy.get('withheld_in_countries', []),
            protected=pick('protected', privacy.get('protected'), False),
            profile_image_shape=data.get('profile_image_shape', ''),
            creator_subscriptions_count=data.get('creator_subscriptions_count', 0),
            professional=data.get('professional'),
            highlights_info=data.get('highlights_info'),
            affiliates_highlighted_label=data.get('affiliates_highlighted_label'),
            verification_info=data.get('verification_info'),
            super_follow_eligible=data.get('super_follow_eligible', False),
            super_following=data.get('super_following', False),
            super_followed_by=data.get('super_followed_by', False),
            follow_request_sent=pick('follow_request_sent', data.get('follow_request_sent'), None),
            notifications=pick('notifications', notifications.get('notifications_enabled'), None),
            profile_interstitial_type=pick(
                'profile_interstitial_type', metadata.get('profile_interstitial_type'), ''
            ),
            following=relation('following'),
            followed_by=relation('followed_by'),
            blocking=relation('blocking'),
            blocked_by=relation('blocked_by'),
            muting=relation('muting'),
        )

    @property
    def created_at_datetime(self) -> datetime:
        return timestamp_to_datetime(self.created_at)

    async def get_tweets(
        self,
        tweet_type: Literal['Tweets', 'Replies', 'Media', 'Likes'],
        count: int = 40,
    ) -> Result[Tweet]:
        """
        Retrieves the user's tweets.

        Parameters
        ----------
        tweet_type : {'Tweets', 'Replies', 'Media', 'Likes'}
            The type of tweets to retrieve.
        count : :class:`int`, default=40
            The number of tweets to retrieve.

        Returns
        -------
        Result[:class:`Tweet`]
            A Result object containing a list of `Tweet` objects.
        """
        return await self._client.get_user_tweets(self.id, tweet_type, count)

    async def get_about(self) -> AccountAbout:
        """Retrieves the "About this account" information for the user."""
        return await self._client.get_user_about(self.screen_name)

    async def follow(self) -> Response:
        """Follows the user."""
        return await self._client.follow_user(self.id)

    async def unfollow(self) -> Response:
        """Unfollows the user."""
        return await self._client.unfollow_user(self.id)

    async def block(self) -> Response:
        """Blocks the user."""
        return await self._client.block_user(self.id)

    async def unblock(self) -> Response:
        """Unblocks the user."""
        return await self._client.unblock_user(self.id)

    async def mute(self) -> Response:
        """Mutes the user."""
        return await self._client.mute_user(self.id)

    async def unmute(self) -> Response:
        """Unmutes the user."""
        return await self._client.unmute_user(self.id)

    async def get_followers(self, count: int = 20) -> Result[User]:
        """Retrieves a list of followers for the user."""
        return await self._client.get_user_followers(self.id, count)

    async def get_verified_followers(self, count: int = 20) -> Result[User]:
        """Retrieves a list of verified followers for the user."""
        return await self._client.get_user_verified_followers(self.id, count)

    async def get_followers_you_know(self, count: int = 20) -> Result[User]:
        """Retrieves a list of followers whom the user might know."""
        return await self._client.get_user_followers_you_know(self.id, count)

    async def get_following(self, count: int = 20) -> Result[User]:
        """Retrieves a list of users whom the user is following."""
        return await self._client.get_user_following(self.id, count)

    async def get_subscriptions(self, count: int = 20) -> Result[User]:
        """Retrieves a list of users whom the user is subscribed to."""
        return await self._client.get_user_subscriptions(self.id, count)

    async def get_latest_followers(
        self, count: int | None = None, cursor: str | None = None
    ) -> Result[User]:
        """Retrieves the latest followers. Max count: 200."""
        return await self._client.get_latest_followers(
            self.id, count=count, cursor=cursor
        )

    async def get_latest_friends(
        self, count: int | None = None, cursor: str | None = None
    ) -> Result[User]:
        """Retrieves the latest friends (following users). Max count: 200."""
        return await self._client.get_latest_friends(
            self.id, count=count, cursor=cursor
        )

    async def send_dm(
        self, text: str, media_id: str = None, reply_to=None
    ) -> Message:
        """
        Send a direct message to the user.

        Parameters
        ----------
        text : :class:`str`
            The text content of the direct message.
        media_id : :class:`str`, default=None
            The media ID associated with any media content
            to be included in the message.
        reply_to : :class:`str`, default=None
            Message ID to reply to.

        Returns
        -------
        :class:`Message`
            `Message` object containing information about the message sent.
        """
        return await self._client.send_dm(self.id, text, media_id, reply_to)

    async def get_dm_history(self, max_id: str = None) -> Result[Message]:
        """Retrieves the DM conversation history with the user."""
        return await self._client.get_dm_history(self.id, max_id)

    async def get_highlights_tweets(
        self, count: int = 20, cursor: str | None = None
    ) -> Result[Tweet]:
        """Retrieves highlighted tweets from the user's timeline."""
        return await self._client.get_user_highlights_tweets(self.id, count, cursor)

    async def update(self) -> None:
        new = await self._client.get_user_by_id(self.id)
        self.__dict__.update(new.__dict__)

    def __repr__(self) -> str:
        return f'<User id="{self.id}">'

    def __eq__(self, other: object) -> bool:
        return isinstance(other, User) and self.id == other.id

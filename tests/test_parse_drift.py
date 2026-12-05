"""Items twikit drops while parsing are reported (twikit.drift), never silently lost.

An empty search page used to be the only trace of X changing a tweet's shape:
``tweet_from_data`` returned None and ``search_tweet`` swallowed KeyError. Each drop
now reaches the installed reporter with the missing key path (never a value).
"""

import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

from twikit import drift
from twikit.client import client as client_mod
from twikit.client.client import Client
from twikit.tweet import tweet_from_data
from twikit.x_client_transaction import utils


@pytest.fixture
def reports():
    got: list[tuple[str, str, str]] = []
    drift.set_reporter(lambda op, reason, path: got.append((op, reason, path)))
    yield got
    drift.set_reporter(None)


USER = {"__typename": "User", "rest_id": "1", "core": {"screen_name": "a", "name": "A"}}
LEGACY = {"created_at": "Fri Oct 30 14:09:15 +0000 2026", "full_text": "hi", "lang": "en"}


def _entry(result: dict) -> dict:
    return {"entryId": "tweet-1", "content": {"itemContent": {"tweet_results": {"result": result}}}}


def _tweet(**parts) -> dict:
    data = {"__typename": "Tweet", "rest_id": "1", "core": {"user_results": {"result": USER}}, "legacy": LEGACY}
    data.update(parts)
    return {k: v for k, v in data.items() if v is not None}


def test_whole_tweet_parses_without_a_report(reports):
    assert tweet_from_data(None, _entry(_tweet())) is not None
    assert reports == []


@pytest.mark.parametrize(
    "parts, reason, path",
    [
        ({"legacy": None}, "missing_legacy", "tweet.legacy"),
        ({"core": None}, "missing_core", "tweet.core"),
        ({"core": {"user_results": {}}}, "missing_author", "tweet.core.user_results.result"),
    ],
)
def test_a_tweet_missing_a_part_is_reported(reports, parts, reason, path):
    assert tweet_from_data(None, _entry(_tweet(**parts))) is None
    assert reports == [("tweet_from_data", reason, path)]


def test_visibility_wrapped_tweet_is_reported_too(reports):
    wrapped = {"__typename": "TweetWithVisibilityResults", "tweet": _tweet(legacy=None)}
    assert tweet_from_data(None, _entry(wrapped)) is None
    assert reports == [("tweet_from_data", "missing_legacy", "tweet.legacy")]


@pytest.mark.parametrize(
    "result",
    [
        {"__typename": "TweetTombstone", "tombstone": {}},
        {"__typename": "TweetUnavailable", "reason": "Suspended"},
    ],
)
def test_x_saying_the_tweet_is_gone_is_not_drift(reports, result):
    assert tweet_from_data(None, _entry(result)) is None
    assert reports == []


def test_a_reporter_that_raises_never_breaks_parsing():
    def boom(*_):
        raise RuntimeError("metrics down")

    drift.set_reporter(boom)
    try:
        assert tweet_from_data(None, _entry(_tweet(legacy=None))) is None
    finally:
        drift.set_reporter(None)


def test_key_path_names_fields_only():
    assert drift.key_path(KeyError("legacy")) == "legacy"
    assert drift.key_path(KeyError("1866193842104451072")) == ""
    assert drift.key_path(KeyError("with space")) == ""
    assert drift.key_path(ValueError("legacy")) == ""


def _client(response: dict) -> Client:
    client = object.__new__(Client)
    client.gql = MagicMock(search_timeline=AsyncMock(return_value=(response, None)))
    return client


def _timeline(entries: list) -> dict:
    return {"data": {"search_by_raw_query": {"search_timeline": {"timeline": {
        "instructions": [{"type": "TimelineAddEntries", "entries": entries}]
    }}}}}


def test_search_reports_the_key_error_it_swallows(reports, monkeypatch):
    def broken(*_args, **_kw):
        raise KeyError("legacy")

    monkeypatch.setattr(client_mod, "tweet_from_data", broken)
    result = asyncio.run(_client(_timeline([_entry(_tweet())])).search_tweet("q", "Latest"))
    assert list(result) == []
    assert reports == [("search_tweet", "key_error", "legacy")]


def test_empty_media_page_is_an_answer_not_an_error(reports):
    result = asyncio.run(_client(_timeline([])).search_tweet("q", "Media"))
    assert list(result) == []
    assert reports == []


class _Resp:
    def __init__(self, status: int, location: str = "") -> None:
        self.status_code = status
        self.headers = {"location": location} if location else {}


@pytest.mark.parametrize(
    "location, named",
    [
        ("https://x.com/account/access", True),
        ("/account/access?lang=en", True),
        ("/i/flow/login", False),
        ("https://evil.example/account/access", False),
    ],
)
def test_account_access_redirect_is_named(location, named):
    with pytest.raises(Exception) as exc:
        utils._raise_if_not_app_shell(_Resp(302, location), first=True)
    assert type(exc.value).__name__ == "AccountStateError"
    assert ("to /account/access" in str(exc.value)) is named
    assert "not a logged-in app shell" in str(exc.value)

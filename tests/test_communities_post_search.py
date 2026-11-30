"""Search of posts across communities (the Top and Latest tabs of X's community search).

``x.com/i/communities/suggested?q=...`` has three tabs. The first lists
communities by name (``search_community``). The other two search posts across
every community, and each post names its community. What all three return
depends on the account's content settings: with X's defaults they leave out
18+ communities and sensitive posts (measured 2026-11-30). These tests need no
account: the transport is faked.
"""

from unittest.mock import AsyncMock

import pytest

from twikit.client.client import Client
from twikit.client.gql import Endpoint, GQLClient
from twikit.constants import TIMELINE_FEATURES
from twikit.utils import Result


def _entry(
    tweet_id: str,
    community_id: str | None,
    community_name: str | None,
    wrapped: bool = False,
    id_only_in_link: bool = False,
) -> dict:
    tweet = {
        "__typename": "Tweet",
        "rest_id": tweet_id,
        "core": {
            "user_results": {
                "result": {
                    "__typename": "User",
                    "rest_id": "42",
                    "legacy": {"screen_name": "someone", "name": "Someone", "created_at": "Mon Jan 01 00:00:00 +0000 2024"},
                }
            }
        },
        "legacy": {"id_str": tweet_id, "full_text": f"tweet {tweet_id}", "created_at": "Mon Jan 01 00:00:00 +0000 2024", "lang": "en"},
    }
    if community_id is not None and not id_only_in_link:
        tweet["community_results"] = {"result": {"__typename": "Community", "id_str": community_id}}
    # X wraps a post with a visibility notice (sensitive media) one level deeper.
    result = {"__typename": "TweetWithVisibilityResults", "tweet": tweet} if wrapped else tweet
    item = {"__typename": "TimelineTweet", "itemType": "TimelineTweet"}
    if community_name is not None:
        item["socialContext"] = {
            "contextType": "Community",
            "landingUrl": {"url": f"https://twitter.com/i/communities/{community_id}", "urlType": "ExternalUrl"},
            "text": community_name,
            "type": "TimelineGeneralContext",
        }
    item["tweetDisplayType"] = "Tweet"
    item["tweet_results"] = {"result": result}
    return {"entryId": f"tweet-{tweet_id}", "content": {"entryType": "TimelineTimelineItem", "itemContent": item}}


def _response(page_key: str, entries: list) -> dict:
    return {
        "data": {
            "search_by_raw_query": {
                page_key: {
                    "timeline": {
                        "instructions": [
                            {"type": "TimelineClearCache"},
                            {"type": "TimelineTerminateTimeline", "direction": "Top"},
                            {"type": "TimelineAddEntries", "entries": entries},
                        ]
                    }
                }
            }
        }
    }


CURSOR = {"entryId": "cursor-bottom-1", "content": {"entryType": "TimelineTimelineCursor", "value": "NEXT", "cursorType": "Bottom"}}


def _client() -> Client:
    client = Client.__new__(Client)  # no network/session needed
    client.gql = AsyncMock()
    return client


async def test_each_tweet_names_its_community():
    client = _client()
    entries = [
        _entry("1", "100", "Python"),
        _entry("2", "200", "Adults only", wrapped=True),
        _entry("3", None, None),  # a post whose entry names no community still parses
        # X sometimes leaves the community out of the post: the entry's link has its id
        _entry("4", "300", "Linked only", id_only_in_link=True),
        CURSOR,
    ]
    client.gql.global_communities_post_search.return_value = (_response("communities_posts_search_page", entries), None)

    result = await client.search_communities_tweet("python")

    assert isinstance(result, Result)
    assert [(t.id, t.community_id, t.community_name) for t in result] == [
        ("1", "100", "Python"),
        ("2", "200", "Adults only"),
        ("3", None, None),
        ("4", "300", "Linked only"),
    ]
    assert result.next_cursor == "NEXT"
    client.gql.global_communities_post_search.assert_awaited_once_with("python", "Top", 20, None)


async def test_latest_reads_its_own_page_and_passes_the_cursor():
    client = _client()
    client.gql.global_communities_post_search.return_value = (
        _response("communities_latest_posts_search_page", [_entry("7", "100", "Python"), CURSOR]),
        None,
    )

    result = await client.search_communities_tweet("python", "latest", count=40, cursor="PREV")

    assert [t.id for t in result] == ["7"]
    # the product is normalised, and the next page asks with the page's cursor
    client.gql.global_communities_post_search.assert_awaited_once_with("python", "Latest", 40, "PREV")
    await result.next()
    assert client.gql.global_communities_post_search.await_args.args == ("python", "Latest", 40, "NEXT")


async def test_an_answer_without_entries_is_an_empty_page():
    client = _client()
    empty = {"data": {"search_by_raw_query": {"communities_posts_search_page": {"timeline": {"instructions": []}}}}}
    client.gql.global_communities_post_search.return_value = (empty, None)

    result = await client.search_communities_tweet("zzzz")

    assert list(result) == []
    assert result.next_cursor is None


@pytest.mark.parametrize(
    "product, endpoint",
    [
        ("Top", Endpoint.GLOBAL_COMMUNITIES_POST_SEARCH),
        ("Latest", Endpoint.GLOBAL_COMMUNITIES_LATEST_POST_SEARCH),
    ],
)
async def test_wire_is_the_web_clients(product, endpoint):
    """Top and Latest are two operations; both send {rawQuery, count[, cursor]} in that order."""
    gql = GQLClient.__new__(GQLClient)
    gql.gql_get = AsyncMock(return_value=({}, None))

    await gql.global_communities_post_search("web 3", product, 20, None)
    await gql.global_communities_post_search("web 3", product, 20, "CUR")

    first, second = gql.gql_get.await_args_list
    assert first.args == (endpoint, {"rawQuery": "web 3", "count": 20}, TIMELINE_FEATURES)
    assert list(second.args[1].items()) == [("rawQuery", "web 3"), ("count", 20), ("cursor", "CUR")]
    assert endpoint.rsplit("/", 1)[-1] == (
        "GlobalCommunitiesLatestPostSearchTimeline" if product == "Latest" else "GlobalCommunitiesPostSearchTimeline"
    )

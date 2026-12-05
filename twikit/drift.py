"""Parse drift: parts of X's answer twikit could not read.

twikit drops an item it cannot parse (a tweet without ``legacy`` or without an
author, a timeline entry that raises ``KeyError``) and goes on with the rest of the
page. That keeps a page alive when X changes one item, and hides the change when X
changes them all: the caller gets an empty page that reads as "no results".

Each drop is reported here so the caller can count and log it. ``set_reporter``
installs one callback ``reporter(op, reason, path)``:

- ``op``: the twikit function that dropped the item (``search_tweet``,
  ``tweet_from_data``);
- ``reason``: a short fixed word (``missing_legacy``, ``missing_author``,
  ``missing_core``, ``key_error``);
- ``path``: the key path that was missing. Never a value from the answer.

A reporter that raises is ignored: reporting never breaks parsing.
"""

from __future__ import annotations

import re
from typing import Callable

Reporter = Callable[[str, str, str], None]

_reporter: Reporter | None = None

# A KeyError's key is reported only when it reads as a field name, so a value from
# the answer (an id, a screen name used as a key) never leaves twikit.
_FIELD_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,63}$")


def set_reporter(reporter: Reporter | None) -> None:
    """Install the callback every drop is reported to (``None`` removes it)."""
    global _reporter
    _reporter = reporter


def report(op: str, reason: str, path: str = "") -> None:
    """Report one dropped item to the installed reporter, if any."""
    reporter = _reporter
    if reporter is None:
        return
    try:
        reporter(op, reason, path)
    except Exception:
        pass


def key_path(exc: BaseException) -> str:
    """The missing key of a ``KeyError`` when it is a plain field name, else ``""``."""
    if isinstance(exc, KeyError) and exc.args:
        key = exc.args[0]
        if isinstance(key, str) and _FIELD_NAME.match(key):
            return key
    return ""

"""Helpers for the app's API tests: a decorated API answers a dict, or a Response with the
error envelope (guide 204)."""

from __future__ import annotations

import json
from typing import Any

from werkzeug.wrappers import Response  # type: ignore[import-not-found]  # comes with Frappe


def error_code(response: Any) -> str:
    """The catalog code of a failed call's envelope."""
    if not isinstance(response, Response):
        raise TypeError(f"expected an error, got {response!r}")
    code: str = json.loads(response.get_data())["error"]["code"]
    return code

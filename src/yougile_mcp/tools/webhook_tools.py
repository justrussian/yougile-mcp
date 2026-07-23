"""MCP tools for webhook subscriptions."""

from typing import Any, Dict, List
from urllib.parse import urlparse

from mcp.server.fastmcp import Context

from ...api import webhooks
from ...core import auth
from ...core.client import YouGileClient
from ...core.exceptions import ValidationError
from ...utils.validation import validate_non_empty_string


def _validate_webhook_url(url: str) -> str:
    url = validate_non_empty_string(url, "url")
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValidationError("url must be an absolute HTTP or HTTPS URL")
    return url


async def list_webhooks_tool(
    include_deleted: bool = False,
    ctx: Context = None,
) -> List[Dict[str, Any]]:
    """List webhook subscriptions."""
    async with YouGileClient(auth.auth_manager) as client:
        return await webhooks.get_webhooks(
            client,
            include_deleted=include_deleted,
        )


async def create_webhook_tool(
    url: str,
    event: str,
    ctx: Context = None,
) -> Dict[str, Any]:
    """Create a webhook subscription."""
    data = {
        "url": _validate_webhook_url(url),
        "event": validate_non_empty_string(event, "event"),
    }
    async with YouGileClient(auth.auth_manager) as client:
        return await webhooks.create_webhook(client, data)


async def update_webhook_tool(
    webhook_id: str,
    url: str = None,
    event: str = None,
    disabled: bool = None,
    deleted: bool = None,
    ctx: Context = None,
) -> Dict[str, Any]:
    """Update, disable, or soft-delete a webhook subscription."""
    data: Dict[str, Any] = {}
    if url is not None:
        data["url"] = _validate_webhook_url(url)
    if event is not None:
        data["event"] = validate_non_empty_string(event, "event")
    if disabled is not None:
        data["disabled"] = disabled
    if deleted is not None:
        data["deleted"] = deleted
    if not data:
        raise ValidationError("At least one field must be provided for update")

    async with YouGileClient(auth.auth_manager) as client:
        return await webhooks.update_webhook(client, webhook_id, data)

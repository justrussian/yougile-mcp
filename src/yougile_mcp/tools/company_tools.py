"""MCP tools for company details and settings."""

from typing import Any, Dict

from mcp.server.fastmcp import Context

from ...api import company
from ...core import auth
from ...core.client import YouGileClient
from ...core.exceptions import ValidationError
from ...utils.validation import validate_non_empty_string


async def get_company_details_tool(ctx: Context = None) -> Dict[str, Any]:
    """Get details for the company associated with the current API key."""
    if ctx:
        await ctx.info("Fetching company details...")
    async with YouGileClient(auth.auth_manager) as client:
        return await company.get_company_details(client)


async def update_company_tool(
    title: str = None,
    deleted: bool = None,
    api_data: Dict[str, Any] = None,
    ctx: Context = None,
) -> Dict[str, Any]:
    """Update company fields supported by YouGile API v2."""
    data: Dict[str, Any] = {}
    if title is not None:
        data["title"] = validate_non_empty_string(title, "title")
    if deleted is not None:
        data["deleted"] = deleted
    if api_data is not None:
        data["apiData"] = api_data
    if not data:
        raise ValidationError("At least one field must be provided for update")

    if ctx:
        await ctx.info("Updating company...")
    async with YouGileClient(auth.auth_manager) as client:
        return await company.update_company(client, data)

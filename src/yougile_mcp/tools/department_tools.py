"""MCP tools for department management."""

from typing import Any, Dict, List

from mcp.server.fastmcp import Context

from ...api import departments
from ...core import auth
from ...core.client import YouGileClient
from ...core.exceptions import ValidationError
from ...utils.validation import validate_non_empty_string, validate_uuid


def _validate_parent_id(parent_id: str) -> str:
    if parent_id in {"", "-"}:
        return parent_id
    return validate_uuid(parent_id, "parent_id")


def _validate_department_users(users: Dict[str, str]) -> Dict[str, str]:
    validated = {}
    for user_id, role in users.items():
        validated_id = validate_uuid(user_id, "user_id")
        if role not in {"manager", "member", "", "-"}:
            raise ValidationError(
                "Department user role must be manager, member, empty, or '-'"
            )
        validated[validated_id] = role
    return validated


async def list_departments_tool(
    limit: int = 50,
    offset: int = 0,
    title: str = None,
    parent_id: str = None,
    include_deleted: bool = False,
    ctx: Context = None,
) -> List[Dict[str, Any]]:
    """List departments with API-supported filters."""
    if ctx:
        await ctx.info("Fetching departments...")
    async with YouGileClient(auth.auth_manager) as client:
        return await departments.get_departments(
            client,
            limit=limit,
            offset=offset,
            title=title,
            parent_id=parent_id,
            include_deleted=include_deleted,
        )


async def create_department_tool(
    title: str,
    parent_id: str = None,
    users: Dict[str, str] = None,
    ctx: Context = None,
) -> Dict[str, Any]:
    """Create a department."""
    data: Dict[str, Any] = {
        "title": validate_non_empty_string(title, "title"),
    }
    if parent_id is not None:
        data["parentId"] = _validate_parent_id(parent_id)
    if users is not None:
        data["users"] = _validate_department_users(users)
    async with YouGileClient(auth.auth_manager) as client:
        return await departments.create_department(client, data)


async def get_department_tool(
    department_id: str,
    ctx: Context = None,
) -> Dict[str, Any]:
    """Get a department by ID."""
    async with YouGileClient(auth.auth_manager) as client:
        return await departments.get_department(client, department_id)


async def update_department_tool(
    department_id: str,
    title: str = None,
    parent_id: str = None,
    users: Dict[str, str] = None,
    deleted: bool = None,
    ctx: Context = None,
) -> Dict[str, Any]:
    """Update or soft-delete a department."""
    data: Dict[str, Any] = {}
    if title is not None:
        data["title"] = validate_non_empty_string(title, "title")
    if parent_id is not None:
        data["parentId"] = _validate_parent_id(parent_id)
    if users is not None:
        data["users"] = _validate_department_users(users)
    if deleted is not None:
        data["deleted"] = deleted
    if not data:
        raise ValidationError("At least one field must be provided for update")

    async with YouGileClient(auth.auth_manager) as client:
        return await departments.update_department(client, department_id, data)

"""MCP tools for project-specific roles."""

from typing import Any, Dict, List

from mcp.server.fastmcp import Context

from ...api import project_roles
from ...core import auth
from ...core.client import YouGileClient
from ...core.exceptions import ValidationError
from ...utils.validation import validate_non_empty_string


async def list_project_roles_tool(
    project_id: str,
    limit: int = 50,
    offset: int = 0,
    name: str = None,
    ctx: Context = None,
) -> List[Dict[str, Any]]:
    """List roles defined for a project."""
    async with YouGileClient(auth.auth_manager) as client:
        return await project_roles.get_project_roles(
            client,
            project_id,
            limit=limit,
            offset=offset,
            name=name,
        )


async def create_project_role_tool(
    project_id: str,
    name: str,
    permissions: Dict[str, Any],
    description: str = None,
    ctx: Context = None,
) -> Dict[str, Any]:
    """Create a project role."""
    data: Dict[str, Any] = {
        "name": validate_non_empty_string(name, "name"),
        "permissions": permissions,
    }
    if description is not None:
        data["description"] = description
    async with YouGileClient(auth.auth_manager) as client:
        return await project_roles.create_project_role(client, project_id, data)


async def get_project_role_tool(
    project_id: str,
    role_id: str,
    ctx: Context = None,
) -> Dict[str, Any]:
    """Get a project role by ID."""
    async with YouGileClient(auth.auth_manager) as client:
        return await project_roles.get_project_role(client, project_id, role_id)


async def update_project_role_tool(
    project_id: str,
    role_id: str,
    name: str = None,
    permissions: Dict[str, Any] = None,
    description: str = None,
    ctx: Context = None,
) -> Dict[str, Any]:
    """Update a project role."""
    data: Dict[str, Any] = {}
    if name is not None:
        data["name"] = validate_non_empty_string(name, "name")
    if permissions is not None:
        data["permissions"] = permissions
    if description is not None:
        data["description"] = description
    if not data:
        raise ValidationError("At least one field must be provided for update")
    async with YouGileClient(auth.auth_manager) as client:
        return await project_roles.update_project_role(
            client,
            project_id,
            role_id,
            data,
        )


async def delete_project_role_tool(
    project_id: str,
    role_id: str,
    ctx: Context = None,
) -> Dict[str, Any]:
    """Delete a project role."""
    async with YouGileClient(auth.auth_manager) as client:
        return await project_roles.delete_project_role(client, project_id, role_id)

"""
YouGile Users MCP tools.
User management and invitations (5 endpoints).
"""

from typing import List, Dict, Any
from mcp.server.fastmcp import Context
from ...core import models
from ...core import auth
from ...core.client import YouGileClient
from ...core.exceptions import YouGileError, ValidationError
from ...api import users
from ...utils.validation import validate_uuid, validate_email, validate_non_empty_string


async def list_users_tool(ctx: Context) -> List[models.User]:
    """Get list of all users in the company."""
    try:
        await ctx.info("Fetching users from YouGile...")
        
        async with YouGileClient(auth.auth_manager) as client:
            result = await users.get_users(client)
            
        user_list = [models.User(**user) for user in result]
        
        await ctx.info(f"Successfully retrieved {len(user_list)} users")
        return user_list
        
    except YouGileError as e:
        await ctx.error(f"API error while fetching users: {e.message}")
        raise
    except Exception as e:
        await ctx.error(f"Unexpected error: {str(e)}")
        raise


async def invite_user_tool(
    email: str,
    first_name: str = None,
    last_name: str = None,
    role: str = None,
    departments: List[str] = None,
    ctx: Context = None
) -> models.User:
    """Invite a new user to the company.

    ВАЖНО: YouGile принимает на POST /users ТОЛЬКО поле email. Любое другое
    поле в теле запроса — realName, firstName, lastName, role, departments —
    приводит к ответу `"property X should not exist"`, и запрос отвергается
    ЦЕЛИКОМ. Наружу это выглядит как безмолвный Bad Request.

    Поэтому имя, роль и подразделения здесь задать нельзя: их вписывают в
    веб-интерфейсе после того, как приглашённый примет приглашение.
    Параметры оставлены ради совместимости вызовов и игнорируются.
    """
    try:
        await ctx.info(f"Inviting user: {email}")

        email = validate_email(email)

        ignored = [n for n, v in (("first_name", first_name), ("last_name", last_name),
                                  ("role", role), ("departments", departments)) if v]
        if ignored:
            await ctx.info(
                "YouGile принимает при приглашении только email; "
                f"игнорирую {', '.join(ignored)} — задать их можно в веб-интерфейсе"
            )

        user_data = {"email": email}

        async with YouGileClient(auth.auth_manager) as client:
            result = await users.invite_user(client, user_data)
            
        user = models.User(**result)
        
        await ctx.info(f"Successfully invited user: {email}")
        return user
        
    except ValidationError as e:
        await ctx.error(f"Validation failed: {e.message}")
        raise
    except YouGileError as e:
        await ctx.error(f"API error while inviting user: {e.message}")
        raise
    except Exception as e:
        await ctx.error(f"Unexpected error: {str(e)}")
        raise


async def get_user_tool(user_id: str, ctx: Context) -> models.User:
    """Get detailed information about a specific user."""
    try:
        await ctx.info(f"Fetching user details: {user_id}")
        
        user_id = validate_uuid(user_id, "user_id")
        
        async with YouGileClient(auth.auth_manager) as client:
            result = await users.get_user(client, user_id)
            
        user = models.User(**result)
        
        await ctx.info(f"Successfully retrieved user: {user.real_name}")
        return user
        
    except ValidationError as e:
        await ctx.error(f"Validation failed: {e.message}")
        raise
    except YouGileError as e:
        await ctx.error(f"API error while fetching user: {e.message}")
        raise
    except Exception as e:
        await ctx.error(f"Unexpected error: {str(e)}")
        raise


async def update_user_tool(
    user_id: str,
    is_admin: bool = None,
    first_name: str = None,
    last_name: str = None,
    role: str = None,
    departments: List[str] = None,
    ctx: Context = None
) -> models.User:
    """Update user information.

    ВАЖНО: YouGile на PUT /users/{id} принимает ТОЛЬКО поле isAdmin. Проверено
    прямыми запросами 02.08.2026: realName, firstName, lastName, role и
    departments дают 400 `"property X should not exist"` и отвергают запрос
    целиком. До этой правки инструмент слал только их, поэтому ЛЮБОЙ его вызов
    заканчивался безмолвным Bad Request.

    Имя, роль и подразделения задаются в веб-интерфейсе. Соответствующие
    параметры оставлены ради совместимости вызовов и игнорируются.
    """
    try:
        await ctx.info(f"Updating user: {user_id}")

        user_id = validate_uuid(user_id, "user_id")

        user_data = {}
        if is_admin is not None:
            user_data["isAdmin"] = bool(is_admin)

        ignored = [n for n, v in (("first_name", first_name), ("last_name", last_name),
                                  ("role", role), ("departments", departments)) if v]
        if ignored:
            await ctx.info(
                "YouGile при обновлении пользователя принимает только isAdmin; "
                f"игнорирую {', '.join(ignored)} — задавать в веб-интерфейсе"
            )

        if not user_data:
            raise ValidationError(
                "Через API можно изменить только is_admin. Имя, роль и подразделения "
                "задаются в веб-интерфейсе YouGile."
            )
        
        async with YouGileClient(auth.auth_manager) as client:
            # Update user (returns minimal response with just ID)
            await users.update_user(client, user_id, user_data)
            
            # Fetch complete user data after update
            result = await users.get_user(client, user_id)
            
        user = models.User(**result)
        
        await ctx.info(f"Successfully updated user: {user.real_name}")
        return user
        
    except ValidationError as e:
        await ctx.error(f"Validation failed: {e.message}")
        raise
    except YouGileError as e:
        await ctx.error(f"API error while updating user: {e.message}")
        raise
    except Exception as e:
        await ctx.error(f"Unexpected error: {str(e)}")
        raise


async def remove_user_tool(user_id: str, ctx: Context) -> Dict[str, Any]:
    """Remove user from the company."""
    try:
        await ctx.info(f"Removing user: {user_id}")
        
        user_id = validate_uuid(user_id, "user_id")
        
        async with YouGileClient(auth.auth_manager) as client:
            result = await users.delete_user(client, user_id)
            
        await ctx.info(f"Successfully removed user: {user_id}")
        return {"success": True, "message": "User removed successfully", "user_id": user_id}
        
    except ValidationError as e:
        await ctx.error(f"Validation failed: {e.message}")
        raise
    except YouGileError as e:
        await ctx.error(f"API error while removing user: {e.message}")
        raise
    except Exception as e:
        await ctx.error(f"Unexpected error: {str(e)}")
        raise
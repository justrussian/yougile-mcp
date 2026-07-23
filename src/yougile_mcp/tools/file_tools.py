"""MCP tool for safe multipart file uploads."""

import base64
import binascii
from typing import Any, Dict

from mcp.server.fastmcp import Context

from ...api import files
from ...core import auth
from ...core.client import YouGileClient
from ...core.exceptions import ValidationError
from ...utils.validation import validate_non_empty_string

MAX_UPLOAD_BYTES = 20 * 1024 * 1024


async def upload_file_tool(
    filename: str,
    content_base64: str,
    content_type: str = "application/octet-stream",
    ctx: Context = None,
) -> Dict[str, Any]:
    """Upload base64-encoded content without granting filesystem access."""
    filename = validate_non_empty_string(filename, "filename", max_length=255)
    content_type = validate_non_empty_string(
        content_type,
        "content_type",
        max_length=255,
    )
    try:
        content = base64.b64decode(content_base64, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValidationError("content_base64 must contain valid base64") from exc
    if len(content) > MAX_UPLOAD_BYTES:
        raise ValidationError("Decoded file exceeds the 20 MiB MCP upload limit")

    if ctx:
        await ctx.info(f"Uploading {filename} ({len(content)} bytes)...")
    async with YouGileClient(auth.auth_manager) as client:
        return await files.upload_file(client, filename, content, content_type)

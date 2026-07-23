"""YouGile Files API client (1 endpoint)."""

from typing import Dict, Any
from ..core.client import YouGileClient


async def upload_file(
    client: YouGileClient,
    filename: str,
    content: bytes,
    content_type: str = "application/octet-stream",
) -> Dict[str, Any]:
    """Upload file to YouGile."""
    return await client.request(
        "POST",
        "/upload-file",
        files={"file": (filename, content, content_type)},
    )

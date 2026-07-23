import asyncio
import base64
import unittest
from pathlib import Path

import httpx

from src.api import chats, files
from src.core.auth import AuthManager
from src.core.client import YouGileClient
from src.server import mcp
from src.utils.validation import validate_message_id


class RecordingClient:
    def __init__(self, response):
        self.response = response
        self.calls = []

    async def get(self, path, params=None):
        self.calls.append(("GET", path, params))
        return self.response

    async def request(self, method, path, **kwargs):
        self.calls.append((method, path, kwargs))
        return self.response


class ReleaseTests(unittest.TestCase):
    def test_all_tools_are_registered_and_documented(self):
        tools = asyncio.run(mcp.list_tools())
        names = {tool.name for tool in tools}

        self.assertEqual(len(names), 75)
        self.assertTrue(
            {
                "get_company_details",
                "list_departments",
                "list_project_roles",
                "update_group_chat",
                "list_sprint_stickers",
                "upload_file",
                "list_webhooks",
            }.issubset(names)
        )

        readme = Path(__file__).parents[1].joinpath("README.md").read_text()
        for name in names:
            self.assertIn(f"`{name}`", readme)

    def test_chat_message_id_is_numeric(self):
        self.assertEqual(validate_message_id(1653028146646), 1653028146646)
        with self.assertRaises(Exception):
            validate_message_id("1653028146646")
        with self.assertRaises(Exception):
            validate_message_id(-1)

    def test_chat_list_extracts_paginated_content(self):
        client = RecordingClient({"content": [{"id": 1}]})
        result = asyncio.run(
            chats.get_chat_messages(
                client,
                "00000000-0000-0000-0000-000000000000",
            )
        )

        self.assertEqual(result, [{"id": 1}])
        self.assertEqual(
            client.calls[0][1],
            "/chats/00000000-0000-0000-0000-000000000000/messages",
        )

    def test_file_upload_uses_multipart(self):
        client = RecordingClient({"result": "ok"})
        content = base64.b64decode("SGVsbG8=")
        result = asyncio.run(
            files.upload_file(client, "hello.txt", content, "text/plain")
        )

        self.assertEqual(result, {"result": "ok"})
        _, path, kwargs = client.calls[0]
        self.assertEqual(path, "/upload-file")
        self.assertEqual(
            kwargs["files"]["file"],
            ("hello.txt", b"Hello", "text/plain"),
        )

    def test_http_client_generates_multipart_boundary(self):
        captured = {}

        async def handler(request):
            captured["content_type"] = request.headers["content-type"]
            captured["body"] = await request.aread()
            return httpx.Response(200, json={"result": "ok"})

        async def run():
            auth = AuthManager(
                "example-api-key",
                "00000000-0000-0000-0000-000000000000",
            )
            client = YouGileClient(auth)
            client._client = httpx.AsyncClient(
                base_url="https://example.invalid",
                transport=httpx.MockTransport(handler),
            )
            try:
                return await files.upload_file(
                    client,
                    "hello.txt",
                    b"Hello",
                    "text/plain",
                )
            finally:
                await client._client.aclose()

        self.assertEqual(asyncio.run(run()), {"result": "ok"})
        self.assertTrue(captured["content_type"].startswith("multipart/form-data;"))
        self.assertIn(b'filename="hello.txt"', captured["body"])


if __name__ == "__main__":
    unittest.main()

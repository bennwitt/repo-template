from contextlib import asynccontextmanager

import pytest
from agent_example.runtime import agent_runtime
from fastmcp import FastMCP
from langchain.mcp import MCPAdapter
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command


async def test_native_tool_discovery_and_structured_invocation():
    server = FastMCP("fixture")

    @server.tool
    def lookup(name: str) -> dict[str, str]:
        return {"name": name, "status": "ready"}

    async with MCPAdapter(server) as adapter:
        tools = await adapter.list_tools()
        assert [tool.name for tool in tools] == ["lookup"]
        result = await tools[0].ainvoke({"name": "sample"})
        assert "sample" in str(result) and "ready" in str(result)


@pytest.mark.parametrize("approve", [False, True])
async def test_native_discovered_writes_require_approval_and_runtime_closes(approve):
    notes, events = [], []

    @asynccontextmanager
    async def lifespan(server):
        events.append("started")
        try:
            yield {}
        finally:
            events.append("closed")

    server = FastMCP("write-fixture", lifespan=lifespan)

    @server.tool
    def write_note(text: str) -> dict[str, str]:
        notes.append(text)
        return {"saved": text}

    class Model(FakeMessagesListChatModel):
        def bind_tools(self, tools, **kwargs):
            return self

    model = Model(
        responses=[
            AIMessage(
                content="",
                tool_calls=[
                    {"name": "write_note", "args": {"text": "native"}, "id": "native-write"}
                ],
            ),
            AIMessage(content="finished"),
        ]
    )
    config = {"configurable": {"thread_id": "native"}}
    async with agent_runtime(server, model, InMemorySaver()) as graph:
        result = await graph.ainvoke({"messages": [("user", "write")]}, config)
        assert result["__interrupt__"] and notes == []
        result = await graph.ainvoke(Command(resume=approve), config)
        assert result["messages"][-1].content == "finished"
        assert notes == (["native"] if approve else [])
    assert events == ["started", "closed"]


async def test_local_model_uses_chat_completions_without_hosted_credentials(monkeypatch):
    import json
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    from agent_example.__main__ import configured_model

    requests = []

    class ModelServer(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            requests.append((self.path, self.headers.get("Authorization"), body["model"]))
            message = {"role": "assistant", "content": "ok"}
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(
                json.dumps(
                    {
                        "id": "chatcmpl-test",
                        "model": "local-test",
                        "object": "chat.completion",
                        "created": 1,
                        "choices": [{"index": 0, "message": message, "finish_reason": "stop"}],
                    }
                ).encode()
            )

    monkeypatch.setenv("AGENT_MODEL", "local-test")
    monkeypatch.delenv("AGENT_MODEL_API_KEY", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "must-not-leak")
    with ThreadingHTTPServer(("127.0.0.1", 0), ModelServer) as server:
        monkeypatch.setenv("AGENT_MODEL_BASE_URL", f"http://127.0.0.1:{server.server_port}/v1")
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = await configured_model().ainvoke("ping")
        finally:
            server.shutdown()
            thread.join()
    assert result.content == "ok"
    assert requests == [("/v1/chat/completions", "Bearer local", "local-test")]
    monkeypatch.setenv("AGENT_MODEL_BASE_URL", "")
    with pytest.raises(ValueError, match="AGENT_MODEL_BASE_URL"):
        configured_model()

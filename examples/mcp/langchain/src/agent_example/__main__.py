"""Run the example locally; Azure deployment remains an explicit operator operation."""

import argparse
import asyncio
import os

from langchain.chat_models import init_chat_model
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from agent_example.hosts import foundry_host, http_app
from agent_example.runtime import agent_runtime


def configured_model():
    """Use an explicit Chat Completions endpoint for llama.cpp and vLLM."""
    model = os.environ["AGENT_MODEL"]
    if "AGENT_MODEL_BASE_URL" not in os.environ:
        return init_chat_model(model)
    from urllib.parse import urlsplit

    from langchain_openai import ChatOpenAI

    base = os.environ["AGENT_MODEL_BASE_URL"].strip().rstrip("/")
    url = urlsplit(base)
    if (
        url.scheme not in {"http", "https"}
        or not url.hostname
        or url.username is not None
        or url.query
        or url.fragment
        or not url.path.endswith("/v1")
    ):
        raise ValueError("AGENT_MODEL_BASE_URL must be a Chat Completions base ending in /v1")
    return ChatOpenAI(
        model=model,
        base_url=base,
        api_key=os.environ.get("AGENT_MODEL_API_KEY") or "local",
        use_responses_api=False,
        max_retries=0,
        timeout=60,
    )


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--host", choices=["local", "http", "responses", "invocations"], default="local"
    )
    parser.add_argument("--message", default="List available example records")
    parser.add_argument("--bind", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8088)
    args = parser.parse_args()
    model = configured_model()
    async with (
        AsyncSqliteSaver.from_conn_string(
            os.environ.get("CHECKPOINT_DB", "checkpoints.db")
        ) as saver,
        agent_runtime(os.environ["MCP_SERVER_URL"], model, saver) as graph,
    ):
        if args.host == "local":
            result = await graph.ainvoke(
                {"messages": [("user", args.message)]}, {"configurable": {"thread_id": "local"}}
            )
            print(result["messages"][-1].content)
        elif args.host == "http":
            import uvicorn

            await uvicorn.Server(
                uvicorn.Config(http_app(graph), host=args.bind, port=args.port)
            ).serve()
        else:
            await foundry_host(graph, protocol=args.host).run_async(host=args.bind, port=args.port)


if __name__ == "__main__":
    asyncio.run(main())

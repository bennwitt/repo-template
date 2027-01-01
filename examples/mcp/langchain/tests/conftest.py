"""Keep native and optional hosting tests on loopback, including SDK telemetry."""

import os
import socket

import pytest

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"
os.environ["OTEL_SDK_DISABLED"] = "true"
os.environ["AZURE_MONITOR_DISABLE_STATSBEAT"] = "true"
os.environ.pop("APPLICATIONINSIGHTS_CONNECTION_STRING", None)


@pytest.fixture(scope="session", autouse=True)
def loopback_only():
    connect = socket.socket.connect
    resolve = socket.getaddrinfo

    def local(host):
        if host not in (None, "localhost", "127.0.0.1", "::1", b"localhost", b"127.0.0.1", b"::1"):
            raise OSError("External network access is disabled for MCP fixtures")

    def resolve_local(host, *args, **kwargs):
        local(host)
        return resolve(host, *args, **kwargs)

    def connect_local(sock, address):
        if sock.family in (socket.AF_INET, socket.AF_INET6):
            local(address[0])
        return connect(sock, address)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(socket, "getaddrinfo", resolve_local)
        patch.setattr(socket.socket, "connect", connect_local)
        yield

"""Official MCP SDK 1.x Streamable HTTP server, mounted in the same service."""
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations


def build_mcp(tools):
    mcp = FastMCP("furnace-domain", stateless_http=True, json_response=True,
                  streamable_http_path="/", transport_security=TransportSecuritySettings(
                      enable_dns_rebinding_protection=True,
                      allowed_hosts=["127.0.0.1:*", "localhost:*", "testserver"],
                      allowed_origins=["http://127.0.0.1:*", "http://localhost:*"]))
    # These tools read source systems; evidence writes only affect this service's task record.
    annotations = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True)
    from ..services.tools import TOOL_NAMES, RUNTIME_TOOLS
    for name in TOOL_NAMES:
        if name in RUNTIME_TOOLS and tools.runtime is None:
            continue
        mcp.tool(name=name, annotations=annotations)(getattr(tools, name))
    return mcp

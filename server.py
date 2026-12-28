from mcp.server import MCPServer

mcp = MCPServer("dsa-coach")


@mcp.tool()
def hello(name: str) -> str:
    """Say hello to someone by name."""
    return f"Hello, {name}!"


if __name__ == "__main__":
    mcp.run()
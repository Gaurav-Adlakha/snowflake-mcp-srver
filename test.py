from mcp.server.fastmcp import FastMCP
mcp = FastMCP("test-server")


@mcp.prompt()
def reaserch_query(topic: str) -> str:
    return f"Research query for {topic}"

@mcp.tool()
def echo(text: str) -> str:
    "echo the text"
    return text

@mcp.resource("config://app")
def get_config() -> str:
    return "Configuration data"


if __name__ == "__main__":
    mcp.run("stdio")



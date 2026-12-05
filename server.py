"""Optional MCP adapter for Hermes Agent."""
from mcp.server.fastmcp import FastMCP

from demo import commerce_agent, growth_agent, load_comparison

server = FastMCP("Founder Operations")


@server.tool()
def compare_campaigns(report_date: str) -> dict:
    """Return per-product ad clicks and spend for report_date and the previous day."""
    return growth_agent(load_comparison(report_date))


@server.tool()
def compare_store(report_date: str) -> dict:
    """Return per-product revenue and inventory for report_date and the previous day."""
    return commerce_agent(load_comparison(report_date))


if __name__ == "__main__":
    server.run(transport="stdio")

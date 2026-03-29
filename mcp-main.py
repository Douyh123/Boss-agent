"""Boss直聘 MCP Server — main entry point."""

import argparse

from loguru import logger

from server.tools import create_mcp_server


def main():
    parser = argparse.ArgumentParser(description="Boss直聘 MCP 服务")
    parser.add_argument("--port", "-p", type=int, default=18061, help="端口号 (默认: 18061)")
    parser.add_argument("--headless", action="store_true",  help="无头模式")
    parser.add_argument("--no-headless", action="store_true",default=True, help="显示浏览器")
    args = parser.parse_args()

    headless = not args.no_headless

    logger.info(f"Boss直聘 MCP 服务启动中... (port={args.port}, headless={headless})")

    mcp = create_mcp_server(headless=headless)

    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=args.port,
        stateless_http=True,
    )


if __name__ == "__main__":
    main()

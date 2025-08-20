from mcp.server.fastmcp import FastMCP
import tools

mcp = FastMCP("host info mcp")
mcp.add_tool(tools.get_host_info)

# @mcp.tool("get_host_info", "Get host information")

def main():
    print('Hello from api-mcp')
    mcp.run('stdio')


if __name__ == '__main__':
    main()
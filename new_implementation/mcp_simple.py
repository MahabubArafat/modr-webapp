import asyncio
import os
from langchain_mcp_adapters.client import MultiServerMCPClient

async def main():
    # Path to files directory
    files_path = os.path.join(os.path.dirname(__file__), "files")
    
    # MCP configuration - this automatically spawns the server
    mcp_config = {
        "filesystem": {
            "command": "npx",
            "args": [
                "-y",
                "@modelcontextprotocol/server-filesystem", 
                files_path
            ],
            "transport": "stdio"
        }
    }
    
    # Create client - this spawns the server process
    client = MultiServerMCPClient(mcp_config)
    
    # Get available tools from the server
    tools = await client.get_tools()
    print(f"Available tools: {[tool.name for tool in tools]}")
    
    # Use the server to read a file
    async with client.session("filesystem") as session:
        result = await session.call_tool("read_text_file", {"path": "/home/arafat/personal_projects/deep_research_agent/new_implementation/files/coffee_shops_sf.md"})
        content = result.content[0].text
        print(f"File content: {content}")

if __name__ == "__main__":
    asyncio.run(main())

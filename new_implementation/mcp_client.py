# Simple MCP Example
import asyncio
import os
from langchain_mcp_adapters.client import MultiServerMCPClient
from rich.console import Console
from rich.panel import Panel
from rich.table import Table


async def main():
    console = Console()
    
    # Find the files directory relative to the script location
    script_dir = os.path.dirname(os.path.abspath(__file__))
    sample_docs_path = os.path.join(script_dir, "files")
    
    console.print(f"[bold blue]Sample docs path:[/bold blue] {sample_docs_path}")

    # Check if the directory exists
    if os.path.exists(sample_docs_path):
        console.print(f"[green]✓ Directory exists with files:[/green] {os.listdir(sample_docs_path)}")
    else:
        console.print("[red]✗ Directory does not exist![/red]")
        return

    # MCP Client configuration - filesystem server for local document access
    mcp_config = {
        "filesystem": {
            "command": "npx",
            "args": [
                "-y",  # Auto-install if needed
                "@modelcontextprotocol/server-filesystem",
                sample_docs_path
            ],
            "transport": "stdio"
        }
    }

    console.print(Panel("[bold yellow]Creating MCP client...[/bold yellow]", expand=False))

    client = MultiServerMCPClient(mcp_config)
    console.print("[green]✓ MCP client created successfully![/green]")

    try:
        # Test getting tools
        console.print(Panel("[bold yellow]Getting tools...[/bold yellow]", expand=False))
        tools = await client.get_tools()

        # Create a rich table for tool display
        table = Table(title="Available MCP Tools", show_header=True, header_style="bold magenta")
        table.add_column("Tool Name", style="cyan", width=25)
        table.add_column("Description", style="white", width=80)

        for tool in tools:
            # Truncate long descriptions for better display
            description = tool.description[:77] + "..." if len(tool.description) > 80 else tool.description
            table.add_row(tool.name, description)

        console.print(table)
        console.print(f"[bold green]✓ Successfully retrieved {len(tools)} tools from MCP server[/bold green]")

        # Test file operations using the MCP tools
        if tools:
            console.print(Panel("[bold yellow]Testing MCP operations...[/bold yellow]", expand=False))
            try:
                # Get the first server name from the config
                server_name = list(mcp_config.keys())[0]  # "filesystem"
                
                # Use session context for tool operations
                async with client.session(server_name) as session:
                    # First, list the allowed directories
                    console.print("[cyan]Listing allowed directories...[/cyan]")
                    allowed_dirs = await session.call_tool("list_allowed_directories", {})
                    console.print(f"[dim]Allowed directories: {allowed_dirs}[/dim]")
                    
                    # List contents of the allowed directory (try different path formats)
                    console.print("[cyan]Listing directory contents...[/cyan]")
                    try:
                        # Try using the full path to the files directory
                        dir_contents = await session.call_tool("list_directory", {"path": sample_docs_path})
                        console.print(f"[dim]Directory contents (full path): {dir_contents}[/dim]")
                    except Exception as e:
                        console.print(f"[red]Error with full path: {e}[/red]")
                        # Try empty string for root of allowed directory
                        try:
                            dir_contents = await session.call_tool("list_directory", {"path": ""})
                            console.print(f"[dim]Directory contents (empty path): {dir_contents}[/dim]")
                        except Exception as e2:
                            console.print(f"[red]Error with empty path: {e2}[/red]")
                    
                    # Try to read the sample file using just the filename
                    console.print("[cyan]Reading coffee_shops_sf.md...[/cyan]")
                    result = await session.call_tool("read_text_file", {"path": "coffee_shops_sf.md"})
                    console.print("[green]✓ File read successful![/green]")
                    
                    # Extract content from the result
                    if hasattr(result, 'content') and result.content:
                        if isinstance(result.content, list) and len(result.content) > 0:
                            content = result.content[0].text
                        else:
                            content = str(result.content)
                        console.print(f"[bold green]File content preview:[/bold green]")
                        console.print(f"[dim]{content[:300]}...[/dim]")
                    else:
                        console.print(f"[dim]Full result: {result}[/dim]")
            except Exception as e:
                console.print(f"[red]✗ Error during file operations: {e}[/red]")
    
    except Exception as e:
        console.print(f"[red]✗ Error during MCP operations: {e}[/red]")


if __name__ == "__main__":
    asyncio.run(main())
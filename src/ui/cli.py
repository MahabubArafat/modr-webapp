"""
MODR CLI Application
Command-line interface for the Mother of Deep Research system
"""

import sys
import asyncio
import argparse
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, TimeElapsedColumn
from rich.markdown import Markdown
from rich.prompt import Prompt, Confirm
from rich.text import Text

from ..core import research_workflow
from ..config import config
from .utils import save_report, display_validation_results

console = Console()


class MODRCliApp:
    """CLI Application for MODR research system."""
    
    def __init__(self):
        self.console = console
        self.research_history = []
        
        # Validate configuration
        validation = config.validate_config()
        if not validation['valid']:
            display_validation_results(validation, self.console)
            sys.exit(1)
    
    def display_banner(self):
        """Display the MODR CLI banner."""
        banner = r"""
  __  __  ___  ____  ____  
 |  \/  |/ _ \|  _ \|  _ \ 
 | |\/| | | | | | | | |_) |
 | |  | | |_| | |_| |  _ < 
 |_|  |_|\___/|____/|_| \_\
                           
Mother of Deep Research CLI
A comprehensive research framework
        """
        
        self.console.print(Panel(
            Text(banner, style="bold blue"),
            title="[bold green]Welcome to MODR[/bold green]",
            subtitle="[italic]Deep Research Made Simple[/italic]",
            border_style="blue"
        ))
    
    def get_user_input(self, prompt_text: str = "What would you like to research?") -> str:
        """Get research query from user."""
        return Prompt.ask(
            f"[bold cyan]{prompt_text}[/bold cyan]",
            console=self.console
        )
    
    def display_thinking(self, message: str):
        """Display thinking/processing message."""
        self.console.print(f"[yellow]🤔 {message}[/yellow]")
    
    def display_research_progress(self, stage: str):
        """Display current research stage."""
        self.console.print(f"[green]🔍 {stage}[/green]")
    
    async def run_research(self, query: str) -> dict:
        """Run the MODR research workflow."""
        
        self.display_research_progress("Initializing research workflow...")
        
        # Create input state
        from langchain_core.messages import HumanMessage
        from ..core import AgentInputState
        
        input_state = AgentInputState(messages=[HumanMessage(content=query)])
        
        # Track progress through the workflow
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            TimeElapsedColumn(),
            console=self.console,
            transient=False,
        ) as progress:
            
            # Add progress task
            task = progress.add_task("Processing research request...", total=None)
            
            try:
                # Stream the workflow execution for better progress tracking
                progress.update(task, description="🤔 Analyzing your query...")
                
                result = None
                async for chunk in research_workflow.astream(input_state):
                    if 'clarify_with_user' in chunk:
                        progress.update(task, description="🤔 Understanding your request...")
                    elif 'write_research_brief' in chunk:
                        progress.update(task, description="📝 Creating research plan...")
                    elif 'supervisor_subgraph' in chunk:
                        progress.update(task, description="🔍 Conducting deep research...")
                    elif 'final_report_generation' in chunk:
                        progress.update(task, description="📄 Generating final report...")
                    
                    # Update result with latest chunk
                    if chunk:
                        result = list(chunk.values())[0] if chunk else result
                
                progress.update(task, description="✅ Research completed!")
                return result if result else {}
                
            except Exception as e:
                progress.update(task, description=f"❌ Error: {str(e)}")
                raise e
    
    def display_clarification(self, message: str) -> str:
        """Display clarification question and get response."""
        self.console.print(Panel(
            Markdown(message),
            title="[yellow]Clarification Needed[/yellow]",
            border_style="yellow"
        ))
        
        return self.get_user_input("Please provide more details:")
    
    def display_research_brief(self, brief: str):
        """Display the generated research brief."""
        self.console.print(Panel(
            Markdown(brief),
            title="[blue]Research Brief[/blue]",
            border_style="blue"
        ))
    
    def display_final_report(self, report: str):
        """Display the final research report."""
        self.console.print(Panel(
            Markdown(report),
            title="[green]Final Research Report[/green]",
            border_style="green"
        ))
    
    def display_history(self):
        """Display research history."""
        if not self.research_history:
            self.console.print("[yellow]No research history found.[/yellow]")
            return
        
        self.console.print("\n[bold]Research History:[/bold]")
        for i, item in enumerate(self.research_history, 1):
            query = item.get('query', 'Unknown')[:100] + "..." if len(item.get('query', '')) > 100 else item.get('query', 'Unknown')
            timestamp = item.get('timestamp', 'Unknown')
            self.console.print(f"{i}. [cyan]{query}[/cyan] - {timestamp}")
    
    async def interactive_mode(self):
        """Run the CLI in interactive mode."""
        self.display_banner()
        
        while True:
            try:
                # Get user input
                self.console.print("\n" + "="*60)
                query = self.get_user_input()
                
                if query.lower() in ['quit', 'exit', 'q']:
                    break
                elif query.lower() == 'history':
                    self.display_history()
                    continue
                elif query.lower() == 'help':
                    self.show_help()
                    continue
                
                # Run research
                self.console.print(f"\n[bold]Starting research on:[/bold] {query}")
                
                result = await self.run_research(query)
                
                # Display results
                if 'final_report' in result:
                    self.display_final_report(result['final_report'])
                    
                    # Ask if user wants to save
                    if Confirm.ask("Would you like to save this report?"):
                        filename = Prompt.ask("Enter filename (or press Enter for auto-generated)", default="")
                        if not filename:
                            filename = None
                        saved_path = save_report(result['final_report'], filename, config.reports_dir)
                        self.console.print(f"[green]✅ Report saved to: {saved_path}[/green]")
                    
                    # Add to history
                    import time
                    self.research_history.append({
                        'query': query,
                        'timestamp': time.strftime("%Y-%m-%d %H:%M:%S"),
                        'result': result
                    })
                
                else:
                    self.console.print("[red]❌ Research completed but no final report generated.[/red]")
                
            except KeyboardInterrupt:
                self.console.print("\n[yellow]Research interrupted by user.[/yellow]")
                if Confirm.ask("Do you want to continue with MODR?"):
                    continue
                else:
                    break
            except Exception as e:
                self.console.print(f"[red]❌ An error occurred: {str(e)}[/red]")
                if config.debug_mode:
                    import traceback
                    self.console.print(f"[red]Debug traceback:\n{traceback.format_exc()}[/red]")
                if not Confirm.ask("Do you want to continue with MODR?"):
                    break
        
        self.console.print("\n[bold green]Thank you for using MODR! 🚀[/bold green]")
    
    async def single_query_mode(self, query: str, output_file: Optional[str] = None):
        """Run a single research query."""
        self.display_banner()
        
        try:
            self.console.print(f"\n[bold]Researching:[/bold] {query}")
            
            result = await self.run_research(query)
            
            if 'final_report' in result:
                self.display_final_report(result['final_report'])
                
                if output_file:
                    saved_path = save_report(result['final_report'], output_file, config.reports_dir)
                    self.console.print(f"[green]✅ Report saved to: {saved_path}[/green]")
                else:
                    saved_path = save_report(result['final_report'], None, config.reports_dir)
                    self.console.print(f"[green]✅ Report auto-saved to: {saved_path}[/green]")
            else:
                self.console.print("[red]❌ Research completed but no final report generated.[/red]")
                
        except Exception as e:
            self.console.print(f"[red]❌ Research failed: {str(e)}[/red]")
            if config.debug_mode:
                import traceback
                self.console.print(f"[red]Debug traceback:\n{traceback.format_exc()}[/red]")
            sys.exit(1)
    
    def show_help(self):
        """Show help information."""
        help_text = """
# MODR CLI Help

## Commands:
- **Research Query**: Type any research question to start
- **history**: View your research history
- **help**: Show this help message
- **quit/exit/q**: Exit the application

## Examples:
- "What are the best coffee shops in San Francisco?"
- "Compare electric vehicles available in 2024"
- "Research the latest developments in AI safety"

## Features:
- Interactive clarification questions
- Multi-agent research coordination
- Comprehensive report generation
- Automatic report saving
- Research history tracking
        """
        
        self.console.print(Panel(
            Markdown(help_text),
            title="[blue]MODR Help[/blue]",
            border_style="blue"
        ))


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="MODR - Mother of Deep Research CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  modr cli                                    # Interactive mode
  modr cli "best coffee in SF"               # Single query
  modr cli "AI safety research" -o report.md # Save to specific file
        """
    )
    
    parser.add_argument(
        'query',
        nargs='?',
        help='Research query (if not provided, starts interactive mode)'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='Output file path for the research report'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose output'
    )
    
    args = parser.parse_args()
    
    # Set verbose mode if requested
    if args.verbose:
        config.verbose_output = True
    
    # Create the CLI app
    app = MODRCliApp()
    
    try:
        if args.query:
            # Single query mode
            asyncio.run(app.single_query_mode(args.query, args.output))
        else:
            # Interactive mode
            asyncio.run(app.interactive_mode())
    except KeyboardInterrupt:
        console.print("\n[yellow]Goodbye! 👋[/yellow]")
        sys.exit(0)


if __name__ == "__main__":
    main()

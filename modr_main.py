#!/usr/bin/env python3
"""
MODR Launcher - Universal launcher for Mother of Deep Research
Supports both CLI and GUI modes with improved structure
"""

import sys
import argparse
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.absolute()
sys.path.insert(0, str(project_root))


def main():
    """Main launcher entry point."""
    parser = argparse.ArgumentParser(
        description="MODR - Mother of Deep Research Launcher",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Interface Options:
  gui                 Launch GUI interface (default)
  cli                 Launch CLI interface

CLI Mode Examples:
  modr cli                                  # Interactive CLI mode
  modr cli "best coffee in SF"             # Single query CLI
  modr cli "AI safety research" -o report.md # Save to specific file

GUI Mode Examples:
  modr                                      # Launch GUI (default)
  modr gui                                  # Launch GUI explicitly
        """
    )
    
    # Add subcommands
    subparsers = parser.add_subparsers(dest='interface', help='Interface to launch')
    
    # GUI subcommand
    gui_parser = subparsers.add_parser('gui', help='Launch GUI interface')
    
    # CLI subcommand
    cli_parser = subparsers.add_parser('cli', help='Launch CLI interface')
    cli_parser.add_argument(
        'query',
        nargs='?',
        help='Research query (triggers single query mode)'
    )
    cli_parser.add_argument(
        '-o', '--output',
        help='Output file path for the research report'
    )
    cli_parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose output'
    )
    
    # Global arguments
    parser.add_argument(
        '--version',
        action='version',
        version='MODR 1.0.0'
    )
    
    args = parser.parse_args()
    
    # Default to GUI if no interface specified
    if not args.interface:
        args.interface = 'gui'
    
    # Launch appropriate interface
    if args.interface == 'cli':
        launch_cli(args)
    elif args.interface == 'gui':
        launch_gui()


def launch_cli(args):
    """Launch the CLI interface."""
    try:
        from src.ui.cli import MODRCliApp
        import asyncio
        
        app = MODRCliApp()
        
        if hasattr(args, 'query') and args.query:
            # Single query mode
            output_file = getattr(args, 'output', None)
            asyncio.run(app.single_query_mode(args.query, output_file))
        else:
            # Interactive mode
            asyncio.run(app.interactive_mode())
            
    except ImportError as e:
        print(f"Error: Failed to import CLI components: {e}")
        print("Please ensure all dependencies are installed.")
        sys.exit(1)
    except Exception as e:
        print(f"Error: Failed to launch CLI: {e}")
        sys.exit(1)


def launch_gui():
    """Launch the GUI interface."""
    try:
        from src.ui.gui import MODRGuiApp
        
        app = MODRGuiApp()
        app.run()
        
    except ImportError as e:
        print(f"Error: Failed to import GUI components: {e}")
        print("Please ensure all dependencies are installed.")
        print("You can try running in CLI mode with: modr cli")
        sys.exit(1)
    except Exception as e:
        print(f"Error: Failed to launch GUI: {e}")
        print("You can try running in CLI mode with: modr cli")
        sys.exit(1)


if __name__ == "__main__":
    main()

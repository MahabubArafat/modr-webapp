"""
MODR GUI Application
Graphical user interface for the Mother of Deep Research system
"""

import sys
import asyncio
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
from pathlib import Path
from typing import Optional
import datetime

from ..core import research_workflow
from ..config import config
from .utils import save_report, display_validation_results


class MODRGuiApp:
    """GUI Application for MODR research system."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("MODR - Mother of Deep Research")
        self.root.geometry(f"{config.gui_window_width}x{config.gui_window_height}")
        self.root.minsize(800, 600)
        
        # Configure style
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # State variables
        self.research_history = []
        self.current_research_task = None
        self.research_running = False
        
        # Validate configuration
        validation = config.validate_config()
        if not validation['valid']:
            self._show_validation_error(validation)
            sys.exit(1)
        
        # Setup GUI
        self.setup_gui()
        
    def _show_validation_error(self, validation):
        """Show validation errors in a message box."""
        error_message = "Configuration errors found:\n\n"
        error_message += "\n".join(validation['errors'])
        
        if validation['warnings']:
            error_message += "\n\nWarnings:\n"
            error_message += "\n".join(validation['warnings'])
        
        messagebox.showerror("Configuration Error", error_message)
    
    def setup_gui(self):
        """Setup the main GUI components."""
        
        # Create main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(
            main_frame, 
            text="MODR - Mother of Deep Research", 
            font=("Arial", 18, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Left panel - Input and controls
        left_frame = ttk.LabelFrame(main_frame, text="Research Query", padding="10")
        left_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        left_frame.columnconfigure(0, weight=1)
        
        # Query input
        ttk.Label(left_frame, text="What would you like to research?").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        self.query_text = scrolledtext.ScrolledText(left_frame, height=6, wrap=tk.WORD)
        self.query_text.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Buttons frame
        buttons_frame = ttk.Frame(left_frame)
        buttons_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        buttons_frame.columnconfigure(0, weight=1)
        
        self.research_button = ttk.Button(
            buttons_frame, 
            text="Start Research", 
            command=self.start_research
        )
        self.research_button.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
        
        self.stop_button = ttk.Button(
            buttons_frame, 
            text="Stop Research", 
            command=self.stop_research,
            state=tk.DISABLED
        )
        self.stop_button.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
        
        self.clear_button = ttk.Button(
            buttons_frame, 
            text="Clear", 
            command=self.clear_query
        )
        self.clear_button.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
        
        # Progress bar
        self.progress_var = tk.StringVar(value="Ready")
        self.progress_label = ttk.Label(left_frame, textvariable=self.progress_var)
        self.progress_label.grid(row=3, column=0, sticky=tk.W, pady=(0, 5))
        
        self.progress_bar = ttk.Progressbar(left_frame, mode='indeterminate')
        self.progress_bar.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Research history
        history_frame = ttk.LabelFrame(left_frame, text="Research History", padding="5")
        history_frame.grid(row=5, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        history_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(5, weight=1)
        
        self.history_listbox = tk.Listbox(history_frame, height=8)
        self.history_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.history_listbox.bind('<Double-Button-1>', self.load_from_history)
        
        history_scrollbar = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, command=self.history_listbox.yview)
        history_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.history_listbox.configure(yscrollcommand=history_scrollbar.set)
        
        # Right panel - Results
        right_frame = ttk.LabelFrame(main_frame, text="Research Results", padding="10")
        right_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(0, weight=1)
        
        # Results text area
        self.results_text = scrolledtext.ScrolledText(
            right_frame, 
            wrap=tk.WORD, 
            state=tk.DISABLED,
            font=("Consolas", 10)
        )
        self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Results control buttons
        results_buttons_frame = ttk.Frame(right_frame)
        results_buttons_frame.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        self.save_button = ttk.Button(
            results_buttons_frame, 
            text="Save Report", 
            command=self.save_report_dialog,
            state=tk.DISABLED
        )
        self.save_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.copy_button = ttk.Button(
            results_buttons_frame, 
            text="Copy to Clipboard", 
            command=self.copy_to_clipboard,
            state=tk.DISABLED
        )
        self.copy_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.clear_results_button = ttk.Button(
            results_buttons_frame, 
            text="Clear Results", 
            command=self.clear_results
        )
        self.clear_results_button.pack(side=tk.LEFT)
        
        # Menu bar
        self.setup_menu()
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
    def setup_menu(self):
        """Setup the application menu."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Research", command=self.clear_query, accelerator="Ctrl+N")
        file_menu.add_separator()
        file_menu.add_command(label="Save Report", command=self.save_report_dialog, accelerator="Ctrl+S")
        file_menu.add_command(label="Save Report As...", command=self.save_report_as, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit, accelerator="Ctrl+Q")
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Copy Results", command=self.copy_to_clipboard, accelerator="Ctrl+C")
        edit_menu.add_command(label="Clear Query", command=self.clear_query)
        edit_menu.add_command(label="Clear Results", command=self.clear_results)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
        help_menu.add_command(label="Usage Guide", command=self.show_help)
        
        # Keyboard shortcuts
        self.root.bind('<Control-n>', lambda e: self.clear_query())
        self.root.bind('<Control-s>', lambda e: self.save_report_dialog())
        self.root.bind('<Control-c>', lambda e: self.copy_to_clipboard())
        self.root.bind('<Control-q>', lambda e: self.root.quit())
        self.root.bind('<Return>', lambda e: self.start_research() if not self.research_running else None)
        
    def start_research(self):
        """Start the research process."""
        query = self.query_text.get("1.0", tk.END).strip()
        
        if not query:
            messagebox.showwarning("Input Required", "Please enter a research query.")
            return
        
        if self.research_running:
            messagebox.showinfo("Research in Progress", "A research is already running. Please wait for it to complete.")
            return
        
        # Update UI state
        self.research_running = True
        self.research_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.progress_bar.start(10)
        self.progress_var.set("Starting research...")
        self.status_var.set("Research in progress...")
        
        # Clear previous results
        self.clear_results()
        
        # Start research in a separate thread
        self.current_research_task = threading.Thread(
            target=self.run_research_thread, 
            args=(query,)
        )
        self.current_research_task.start()
        
    def stop_research(self):
        """Stop the current research."""
        if self.current_research_task and self.current_research_task.is_alive():
            self.research_running = False
            self.update_status("Research stopped by user")
        
    def run_research_thread(self, query: str):
        """Run research in a separate thread."""
        try:
            # Create new event loop for this thread
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # Run the research
            result = loop.run_until_complete(self.run_research_async(query))
            
            # Update UI in main thread
            self.root.after(0, self.research_completed, query, result)
            
        except Exception as e:
            # Handle errors in main thread
            self.root.after(0, self.research_error, str(e))
        finally:
            loop.close()
    
    async def run_research_async(self, query: str):
        """Run the actual research asynchronously."""
        from langchain_core.messages import HumanMessage
        from ..core import AgentInputState
        
        # Update progress
        self.root.after(0, lambda: self.progress_var.set("Initializing research workflow..."))
        
        # Create input state
        input_state = AgentInputState(messages=[HumanMessage(content=query)])
        
        # Update progress
        self.root.after(0, lambda: self.progress_var.set("Running multi-agent research..."))
        
        # Run the agent workflow
        result = await research_workflow.ainvoke(input_state)
        
        return result
    
    def research_completed(self, query: str, result: dict):
        """Handle completed research."""
        self.research_running = False
        self.research_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.progress_bar.stop()
        self.progress_var.set("Research completed!")
        self.status_var.set("Research completed successfully")
        
        # Display results
        if 'final_report' in result:
            self.display_results(result['final_report'])
            
            # Add to history
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            history_item = f"[{timestamp}] {query[:50]}{'...' if len(query) > 50 else ''}"
            self.research_history.append({
                'display': history_item,
                'query': query,
                'result': result,
                'timestamp': timestamp
            })
            self.history_listbox.insert(tk.END, history_item)
            
            # Enable save buttons
            self.save_button.config(state=tk.NORMAL)
            self.copy_button.config(state=tk.NORMAL)
        else:
            self.display_results("Research completed but no final report was generated.")
            messagebox.showwarning("Incomplete Research", "Research completed but no final report was generated.")
    
    def research_error(self, error_message: str):
        """Handle research errors."""
        self.research_running = False
        self.research_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.progress_bar.stop()
        self.progress_var.set("Research failed")
        self.status_var.set(f"Research failed: {error_message}")
        
        error_text = f"❌ Research failed with error:\n\n{error_message}"
        self.display_results(error_text)
        
        messagebox.showerror("Research Error", f"Research failed with error:\n\n{error_message}")
    
    def display_results(self, text: str):
        """Display research results in the text area."""
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete("1.0", tk.END)
        self.results_text.insert("1.0", text)
        self.results_text.config(state=tk.DISABLED)
    
    def clear_query(self):
        """Clear the query input."""
        self.query_text.delete("1.0", tk.END)
        self.query_text.focus()
    
    def clear_results(self):
        """Clear the results area."""
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete("1.0", tk.END)
        self.results_text.config(state=tk.DISABLED)
        self.save_button.config(state=tk.DISABLED)
        self.copy_button.config(state=tk.DISABLED)
    
    def save_report_dialog(self):
        """Save the current report."""
        content = self.results_text.get("1.0", tk.END).strip()
        if not content:
            messagebox.showwarning("No Content", "No report content to save.")
            return
        
        # Generate default filename
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        default_filename = f"modr_report_{timestamp}.md"
        
        filename = filedialog.asksaveasfilename(
            initialdir=config.reports_dir,
            initialfile=default_filename,
            defaultextension=".md",
            filetypes=[("Markdown files", "*.md"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                saved_path = save_report(content, filename, config.reports_dir)
                messagebox.showinfo("Success", f"Report saved to:\n{saved_path}")
                self.status_var.set(f"Report saved to {Path(saved_path).name}")
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save report:\n{str(e)}")
    
    def save_report_as(self):
        """Save report with a custom filename."""
        self.save_report_dialog()  # The save_report_dialog method already handles file dialog
    
    def copy_to_clipboard(self):
        """Copy results to clipboard."""
        content = self.results_text.get("1.0", tk.END).strip()
        if not content:
            messagebox.showwarning("No Content", "No content to copy.")
            return
        
        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        self.status_var.set("Content copied to clipboard")
        messagebox.showinfo("Success", "Report content copied to clipboard.")
    
    def load_from_history(self, event):
        """Load a query from research history."""
        selection = self.history_listbox.curselection()
        if selection:
            index = selection[0]
            history_item = self.research_history[index]
            
            # Load query
            self.query_text.delete("1.0", tk.END)
            self.query_text.insert("1.0", history_item['query'])
            
            # Load results if available
            if 'result' in history_item and 'final_report' in history_item['result']:
                self.display_results(history_item['result']['final_report'])
                self.save_button.config(state=tk.NORMAL)
                self.copy_button.config(state=tk.NORMAL)
    
    def update_status(self, message: str):
        """Update the status bar."""
        self.status_var.set(message)
    
    def show_about(self):
        """Show about dialog."""
        about_text = f"""MODR - Mother of Deep Research

A comprehensive framework for deep learning research from scratch.

Features:
• Multi-agent research coordination
• Intelligent query clarification
• Web search and file system integration
• Comprehensive report generation
• Research history tracking

Version: {config.__version__ if hasattr(config, '__version__') else '1.0.0'}
Configuration: {config.default_model}
        """
        messagebox.showinfo("About MODR", about_text)
    
    def show_help(self):
        """Show help dialog."""
        help_text = """MODR Usage Guide

Getting Started:
1. Enter your research query in the left panel
2. Click "Start Research" or press Enter
3. Wait for the multi-agent system to complete research
4. Review the generated report in the right panel
5. Save or copy the report as needed

Features:
• Interactive research clarification
• Real-time progress tracking
• Research history with double-click loading
• Export reports in multiple formats
• Keyboard shortcuts for efficiency

Keyboard Shortcuts:
• Ctrl+N: New research (clear query)
• Ctrl+S: Save report
• Ctrl+C: Copy results to clipboard
• Ctrl+Q: Exit application
• Enter: Start research (when not running)

Tips:
• Be specific in your queries for better results
• Use the history feature to revisit previous research
• The system will ask clarifying questions when needed
        """
        
        # Create a custom help window
        help_window = tk.Toplevel(self.root)
        help_window.title("MODR Help")
        help_window.geometry("600x500")
        help_window.transient(self.root)
        help_window.grab_set()
        
        help_text_widget = scrolledtext.ScrolledText(help_window, wrap=tk.WORD, padx=10, pady=10)
        help_text_widget.pack(fill=tk.BOTH, expand=True)
        help_text_widget.insert("1.0", help_text)
        help_text_widget.config(state=tk.DISABLED)
        
        close_button = ttk.Button(help_window, text="Close", command=help_window.destroy)
        close_button.pack(pady=10)
    
    def run(self):
        """Run the GUI application."""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self.root.quit()


def main():
    """Main GUI entry point."""
    try:
        app = MODRGuiApp()
        app.run()
    except Exception as e:
        messagebox.showerror("Startup Error", f"Failed to start MODR GUI:\n{str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()

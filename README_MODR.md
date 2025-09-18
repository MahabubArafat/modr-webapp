# MODR - Mother of Deep Research

A comprehensive multi-agent research framework that conducts deep, structured research from scratch using AI agents.

## 🚀 Features

- **Multi-Agent Research**: Coordinated research using supervisor and worker agents
- **Intelligent Clarification**: Interactive questioning to refine research scope
- **Web & File Search**: Integration with Tavily web search and MCP file system access
- **Dual Interface**: Both GUI and CLI applications available
- **Report Generation**: Comprehensive markdown reports with structured findings
- **Research History**: Track and revisit previous research sessions
- **Export Options**: Save reports in multiple formats

## 🏗️ Architecture

MODR uses a sophisticated multi-agent architecture:

1. **Scoping Agent**: Clarifies user requirements and generates research briefs
2. **Supervisor Agent**: Coordinates research activities and delegates tasks
3. **Research Agents**: Specialized agents for web search and file analysis
4. **Report Generator**: Synthesizes findings into comprehensive reports

## 📦 Installation

### Quick Setup

1. **Clone and navigate to the project:**
   ```bash
   cd deep_research_agent
   ```

2. **Run the setup script:**
   ```bash
   python setup_modr.py
   ```

3. **Configure your API keys in `.env`:**
   ```bash
   # Edit the .env file
   OPENAI_API_KEY=your_openai_api_key_here
   TAVILY_API_KEY=your_tavily_api_key_here
   ```

### Manual Installation

1. **Install dependencies:**
   ```bash
   # Using uv (recommended)
   uv sync
   
   # Or using pip
   pip install -r requirements.txt
   ```

2. **Create necessary directories:**
   ```bash
   mkdir -p reports new_implementation/files
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

## 🖥️ Usage

### GUI Mode (Default)

Launch the graphical interface:

```bash
python modr.py
# or
python modr.py --gui
```

**GUI Features:**
- Interactive research query input
- Real-time progress tracking
- Research history with click-to-load
- Built-in report viewer and editor
- Export and sharing options
- Keyboard shortcuts for efficiency

### CLI Mode

Launch the command-line interface:

```bash
# Interactive mode
python modr.py --cli

# Single query mode
python modr.py --cli "What are the best electric vehicles in 2024?"

# Save to specific file
python modr.py --cli "AI safety research overview" -o ai_safety_report.md
```

**CLI Features:**
- Rich text formatting and progress indicators
- Interactive clarification prompts
- Research history tracking
- Automatic report saving
- Markdown report generation

## 📋 Examples

### Research Queries

**Product Research:**
```
"Compare the top 5 coffee shops in San Francisco based on quality, atmosphere, and price"
```

**Technical Research:**
```
"Analyze the latest developments in transformer architecture improvements for LLMs in 2024"
```

**Market Research:**
```
"Research sustainable fashion brands with ethical manufacturing practices under $200 price point"
```

**Academic Research:**
```
"Comprehensive overview of quantum computing applications in cryptography"
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Required API Keys
OPENAI_API_KEY=your_openai_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here

# Optional API Keys
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

### Model Configuration

You can modify model settings in `new_implementation/MODR.py`:

```python
# Main research model
model = init_chat_model(model="openai:gpt-4o", temperature=0.0)

# Summarization model
summarization_model = init_chat_model(model="openai:gpt-4o-mini")

# Report generation model
writer_model = init_chat_model(model="openai:gpt-4o", max_tokens=32000)
```

## 📁 Project Structure

```
deep_research_agent/
├── modr.py                 # Main launcher script
├── modr_cli.py            # CLI application
├── modr_gui.py            # GUI application
├── setup_modr.py          # Setup script
├── requirements.txt       # Dependencies
├── pyproject.toml         # Project configuration
├── .env                   # Environment variables
├── reports/               # Generated reports
├── new_implementation/    # Core MODR framework
│   ├── MODR.py           # Main research workflow
│   ├── prompts.py        # System prompts
│   ├── mcp_client.py     # MCP integration
│   └── files/            # Local research files
```

## 🎯 Key Components

### Research Workflow

1. **Query Clarification**: System asks clarifying questions if needed
2. **Research Brief Generation**: Converts conversation to structured research plan
3. **Multi-Agent Research**: Supervisor coordinates parallel research agents
4. **Information Synthesis**: Findings are compressed and structured
5. **Report Generation**: Comprehensive final report is created

### Agent Types

- **Clarification Agent**: Determines if user input needs clarification
- **Supervisor Agent**: Coordinates research activities and task delegation
- **Web Research Agent**: Conducts searches using Tavily API
- **File Research Agent**: Analyzes local documents using MCP
- **Report Writer**: Synthesizes findings into comprehensive reports

### Tool Integration

- **Tavily Search**: Web search with content summarization
- **MCP File System**: Local file analysis and research
- **Think Tool**: Strategic reflection and planning
- **Research Coordination**: Multi-agent task delegation

## 🔍 Research Capabilities

### Web Research
- Automated query generation and refinement
- Content summarization and extraction
- Source verification and credibility assessment
- Parallel search execution for efficiency

### File Analysis
- Local document processing via MCP
- Structured information extraction
- Content cross-referencing
- Research note compilation

### Report Generation
- Structured markdown output
- Source citation and references
- Key findings summarization
- Actionable insights extraction

## 🎨 GUI Features

### Main Interface
- **Query Input Panel**: Multi-line text input with formatting
- **Progress Tracking**: Real-time progress with visual indicators
- **Results Display**: Rich text viewer with markdown rendering
- **History Management**: Research history with quick access

### Keyboard Shortcuts
- `Ctrl+N`: New research (clear query)
- `Ctrl+S`: Save report
- `Ctrl+C`: Copy results to clipboard
- `Ctrl+Q`: Exit application
- `Enter`: Start research (when not running)

### Export Options
- Markdown files (.md)
- Plain text files (.txt)
- Custom filename support
- Automatic timestamping

## 🖱️ CLI Features

### Interactive Commands
- `history`: View research history
- `help`: Show usage guide
- `quit/exit/q`: Exit application

### Rich Formatting
- Progress bars with spinner animations
- Colored output for different message types
- Markdown rendering for reports
- Panel layouts for structured display

## 🛠️ Development

### Adding New Features

1. **New Research Tools**: Add to `new_implementation/MODR.py`
2. **Custom Prompts**: Modify `new_implementation/prompts.py`
3. **UI Enhancements**: Update `modr_gui.py` or `modr_cli.py`
4. **Agent Behaviors**: Extend the workflow nodes

### Testing

```bash
# Test basic functionality
python modr.py --cli "test research query"

# Test GUI
python modr.py --gui
```

## 🐛 Troubleshooting

### Common Issues

**Import Errors:**
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check Python version: Requires Python 3.8+

**API Key Issues:**
- Verify `.env` file exists and contains valid API keys
- Check API key permissions and quotas

**GUI Not Starting:**
- Ensure tkinter is available (comes with most Python installations)
- Try CLI mode as fallback: `python modr.py --cli`

**Research Errors:**
- Check internet connection for web search
- Verify API keys are correctly configured
- Review error messages for specific issues

### Getting Help

1. Check the built-in help: `python modr.py --help`
2. Use GUI help menu: Help → Usage Guide
3. Review error logs and stack traces
4. Ensure all environment variables are set correctly

## 📝 License

This project is licensed under the MIT License. See the LICENSE file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 🔮 Future Enhancements

- **Additional Model Providers**: Support for more LLM providers
- **Advanced Search**: Integration with academic databases
- **Collaborative Research**: Multi-user research sessions
- **Research Templates**: Pre-built research workflows
- **Data Visualization**: Charts and graphs in reports
- **Research Analytics**: Usage statistics and insights

---

**Happy Researching with MODR! 🔍✨**

## MODR — Mother of Deep Research

State-of-the-art multi-agent research framework that conducts deep, structured research from scratch using AI agents, generating comprehensive, well-cited markdown reports.

—

### Highlights
- **Multi-Agent Orchestration**: Supervisor + specialized workers for web and file research
- **Interactive Clarification**: Scopes fuzzy prompts into concrete research briefs
- **Web + Local Sources**: Tavily web search and MCP file system integration
- **Dual Interface**: GUI and CLI with rich UX
- **Structured Reports**: Markdown output with citations, history, and export

—

### Table of Contents
- [Architecture](#architecture)
- [Installation](#installation)
  - [Quick Setup](#quick-setup)
  - [Manual Installation](#manual-installation)
- [Usage](#usage)
  - [GUI](#gui)
  - [CLI](#cli)
- [Configuration](#configuration)
- [Project Structure](#project-structure)
- [Capabilities](#capabilities)
- [Development](#development)
- [Troubleshooting](#troubleshooting)
- [Roadmap — What’s Next](#roadmap--whats-next)
- [License](#license)
- [Contributing](#contributing)

—

### Architecture
MODR uses a layered, multi-agent architecture:

1) **Scoping Agent** — Clarifies requirements and produces a research brief
2) **Supervisor Agent** — Plans work, dispatches tasks, merges results
3) **Research Agents** — Specialized web and file researchers
4) **Report Generator** — Synthesizes and structures final reports

—

### Installation

#### Quick Setup
```bash
python setup_modr.py
```
Configure your API keys in `.env`:
```bash
OPENAI_API_KEY=your_openai_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

#### Manual Installation
```bash
# Using uv (recommended)
uv sync

# Or using pip
pip install -r requirements.txt

# Create required directories
mkdir -p reports new_implementation/files

# Environment variables
cp .env.example .env
# Edit .env with your API keys
```

—

### Usage

#### GUI
```bash
python modr.py
# or
python modr.py --gui
```
GUI includes: interactive query input, real-time progress, research history, built-in report viewer/editor, export, and keyboard shortcuts.

#### CLI
```bash
# Interactive mode
python modr.py --cli

# Single query
python modr.py --cli "What are the best electric vehicles in 2024?"

# Save to a specific file
python modr.py --cli "AI safety research overview" -o ai_safety_report.md
```

—

### Configuration
Create a `.env` in the project root:
```env
# Required
OPENAI_API_KEY=your_openai_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here

# Optional
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

Model settings can be adjusted in `new_implementation/MODR.py`.

—

### Project Structure
```
deep_research_agent/
├── modr.py                 # Main launcher script
├── modr_cli.py             # CLI application
├── modr_gui.py             # GUI application
├── setup_modr.py           # Setup script
├── requirements.txt        # Dependencies
├── pyproject.toml          # Project configuration
├── .env                    # Environment variables
├── reports/                # Generated reports
└── new_implementation/     # Core MODR framework
    ├── MODR.py             # Main research workflow
    ├── prompts.py          # System prompts
    ├── mcp_client.py       # MCP integration
    └── files/              # Local research files
```

—

### Capabilities

#### Research Workflow
1) Query clarification → 2) Brief generation → 3) Multi-agent research → 4) Synthesis → 5) Report

#### Web Research
- Automated query generation and refinement
- Content summarization and extraction
- Source verification and credibility assessment
- Parallel search execution

#### File Analysis
- Local document processing via MCP
- Structured extraction and cross-referencing
- Research note compilation

#### Report Generation
- Structured Markdown output
- Citations and references
- Summary and actionable insights

—

### Development

#### Extending MODR
- Add research tools in `new_implementation/MODR.py`
- Customize prompts in `new_implementation/prompts.py`
- Enhance UI in `modr_gui.py` or `modr_cli.py`
- Extend agent behaviors in workflow nodes

#### Testing
```bash
# Basic
python modr.py --cli "test research query"

# GUI
python modr.py --gui
```

—

### Troubleshooting

**Import Errors**
- Ensure dependencies are installed: `pip install -r requirements.txt`
- Requires Python 3.8+

**API Key Issues**
- Verify `.env` exists and keys are valid
- Check key permissions and quotas

**GUI Not Starting**
- Ensure tkinter is available
- Try CLI mode as a fallback: `python modr.py --cli`

**Research Errors**
- Check internet connection
- Verify API keys
- Review error messages for specifics

—

### Roadmap — What’s Next
We are evolving MODR into a modern web application to deliver a frictionless, collaborative research experience.

Short-term (Next 2–4 weeks):
- Web UI MVP (React/Next.js) with auth and session persistence
- Real-time research progress (WebSockets/Server-Sent Events)
- Report viewer and markdown editor with export
- Agent telemetry panel (trace, cost, timings)

Mid-term (1–2 months):
- Retrieval-augmented research memory with embeddings/vector store
- Project workspaces, history, and tagging
- Multi-source ingestion (PDFs, URLs, local files) with queueing
- Pluggable tool system for new research backends/providers

Long-term (Quarter+):
- Multi-user collaboration (shared sessions, comments, mentions)
- Advanced synthesis (tables/figures, citations, bibliography export)
- Query planning and caching for incremental updates
- Cloud deployment templates (Docker + Helm), one-click deploy

Technical Preview: Webapp Concepts
- Frontend: React/Next.js, Markdown-first UI, keyboard-driven workflows
- Backend: FastAPI or Node/Express with task queue (Celery/RQ/BullMQ)
- Realtime: WebSockets/SSE for live agent traces and outputs
- Storage: Postgres + vector DB (pgvector/Weaviate/Qdrant)
- Auth: JWT/NextAuth; role-based project access

If you want early access or to contribute to the webapp, see [Contributing](#contributing).

—

### License
This project is licensed under the MIT License. See the `LICENSE` file for details.

—

### Contributing
Contributions are welcome! Feel free to open issues and submit PRs. Helpful areas:
- UI/UX for the webapp and report editor
- New research tools and providers
- Retrieval/memory and evaluation
- Observability & cost tracking

—

Happy researching with MODR! 🔍✨



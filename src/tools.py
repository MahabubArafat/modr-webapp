"""
MODR Tools Module
Contains all tools used by research agents
"""

import asyncio
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

from tavily import TavilyClient
from langchain_core.tools import tool
from langchain_mcp_adapters.client import MultiServerMCPClient

from .config import config
from .models import get_model


# ===== TOOL SCHEMAS =====

class Summary(BaseModel):
    """Schema for webpage content summarization."""
    summary: str = Field(description="Concise summary of the webpage content")
    key_excerpts: str = Field(description="Important quotes and excerpts from the content")


class ConductResearch(BaseModel):
    """Tool for delegating a research task to a specialized sub-agent."""
    research_topic: str = Field(
        description="The topic to research. Should be a single topic, and should be described in high detail (at least a paragraph).",
    )


class ResearchComplete(BaseModel):
    """Tool for indicating that the research process is complete."""
    pass


# ===== WEB SEARCH TOOLS =====

class TavilySearchTool:
    """Web search tool using Tavily API."""
    
    def __init__(self):
        if not config.tavily_api_key:
            raise ValueError("Tavily API key is required")
        self.client = TavilyClient(api_key=config.tavily_api_key)
        self.summarization_model = get_model('summarization')
    
    def search(self, query: str, max_results: Optional[int] = None) -> List[Dict[str, Any]]:
        """Perform a web search."""
        max_results = max_results or config.max_search_results
        
        try:
            response = self.client.search(
                query=query,
                max_results=max_results,
                include_raw_content=True
            )
            return response.get('results', [])
        except Exception as e:
            return [{"error": f"Search failed: {str(e)}"}]
    
    def search_multiple(self, queries: List[str], max_results_per_query: int = 3) -> List[Dict[str, Any]]:
        """Perform multiple searches in parallel."""
        all_results = []
        
        for query in queries:
            results = self.search(query, max_results_per_query)
            all_results.extend(results)
        
        return all_results
    
    async def summarize_content(self, content: str) -> Dict[str, str]:
        """Summarize webpage content."""
        from .prompts import get_prompt
        
        prompt = get_prompt('summarize_webpage').format(
            webpage_content=content,
            date=self._get_today_str()
        )
        
        try:
            response = await self.summarization_model.ainvoke([{"role": "user", "content": prompt}])
            # Parse the response as JSON
            import json
            return json.loads(response.content)
        except Exception as e:
            return {
                "summary": f"Error summarizing content: {str(e)}",
                "key_excerpts": ""
            }
    
    def _get_today_str(self) -> str:
        """Get current date string."""
        from datetime import datetime
        return datetime.now().strftime("%a %b %-d, %Y")


# ===== MCP TOOLS =====

class MCPClientTool:
    """MCP (Model Context Protocol) client for file system access."""
    
    def __init__(self):
        self._client = None
        self.mcp_config = config.get_mcp_config()
    
    def get_client(self):
        """Get or initialize MCP client lazily."""
        if self._client is None and self.mcp_config:
            self._client = MultiServerMCPClient(self.mcp_config)
        return self._client
    
    async def get_tools(self):
        """Get available MCP tools."""
        client = self.get_client()
        if client:
            return await client.get_tools()
        return []


# ===== UTILITY TOOLS =====

@tool
def think_tool(thoughts: str) -> str:
    """
    Tool for reflection and strategic thinking during research.
    
    Args:
        thoughts: The agent's thoughts and reflections
    
    Returns:
        Confirmation that thoughts have been recorded
    """
    return f"Recorded thoughts: {thoughts}"


# ===== TOOL INSTANCES =====

# Global tool instances
tavily_search = TavilySearchTool()
mcp_client = MCPClientTool()


# ===== TOOL FUNCTIONS =====

@tool
def tavily_search_tool(query: str, max_results: int = None) -> List[Dict[str, Any]]:
    """
    Search the web using Tavily API.
    
    Args:
        query: Search query string
        max_results: Maximum number of results to return
    
    Returns:
        List of search results
    """
    return tavily_search.search(query, max_results)


@tool  
def conduct_research_tool(research_topic: str) -> str:
    """
    Tool for delegating a research task to a specialized sub-agent.
    
    Args:
        research_topic: The topic to research in detail
    
    Returns:
        Research delegation confirmation
    """
    return f"Research task delegated: {research_topic}"


@tool
def research_complete_tool() -> str:
    """
    Tool for indicating that the research process is complete.
    
    Returns:
        Research completion confirmation
    """
    return "Research process marked as complete"


# ===== TOOL COLLECTIONS =====

def get_supervisor_tools():
    """Get tools for the supervisor agent."""
    return [conduct_research_tool, research_complete_tool, think_tool]


def get_research_tools():
    """Get tools for research agents."""
    return [tavily_search_tool, think_tool]


def get_mcp_tools():
    """Get MCP tools if available."""
    if config.mcp_filesystem_enabled:
        # Return MCP tools when available
        return []  # Will be populated dynamically
    return []

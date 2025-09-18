"""
MODR Agents Module
Contains all specialized agents for the research workflow
"""

import json
import asyncio
from typing import List, Dict, Any, Optional, Sequence
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, ToolMessage, filter_messages

from .config import config
from .models import get_model, get_model_with_tools
from .prompts import format_prompt
from .tools import get_supervisor_tools, get_research_tools, tavily_search, think_tool


class ClarificationAgent:
    """Agent responsible for clarifying user requirements."""
    
    def __init__(self):
        self.model = get_model('default')
    
    async def process(self, messages: List[BaseMessage]) -> Dict[str, Any]:
        """
        Process messages to determine if clarification is needed.
        
        Args:
            messages: Conversation history
        
        Returns:
            Dictionary with clarification decision and response
        """
        # Format the clarification prompt
        messages_text = "\n".join([f"{msg.__class__.__name__}: {msg.content}" for msg in messages])
        prompt = format_prompt('clarify_with_user', messages=messages_text)
        
        # Get model response
        response = await self.model.ainvoke([HumanMessage(content=prompt)])
        
        try:
            # Parse JSON response
            result = json.loads(response.content)
            return result
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            return {
                "need_clarification": False,
                "question": "",
                "verification": "I'll proceed with the research based on your request."
            }


class ResearchBriefAgent:
    """Agent responsible for generating research briefs."""
    
    def __init__(self):
        self.model = get_model('default')
    
    async def generate_brief(self, messages: List[BaseMessage]) -> str:
        """
        Generate a research brief from conversation history.
        
        Args:
            messages: Conversation history
        
        Returns:
            Research brief string
        """
        # Format the research brief prompt
        messages_text = "\n".join([f"{msg.__class__.__name__}: {msg.content}" for msg in messages])
        prompt = format_prompt('research_brief', messages=messages_text)
        
        # Get model response
        response = await self.model.ainvoke([HumanMessage(content=prompt)])
        
        return response.content


class ResearchAgent:
    """Individual research agent for conducting focused research."""
    
    def __init__(self):
        self.tools = get_research_tools()
        self.model = get_model_with_tools('default', tools=self.tools)
        self.compress_model = get_model('compress')
    
    async def conduct_research(self, research_topic: str) -> Dict[str, Any]:
        """
        Conduct research on a specific topic.
        
        Args:
            research_topic: The topic to research
        
        Returns:
            Dictionary with compressed research and raw notes
        """
        # Initialize conversation with the research topic
        messages = [
            SystemMessage(content=format_prompt('research_agent')),
            HumanMessage(content=research_topic)
        ]
        
        # Research loop
        iteration_count = 0
        max_iterations = config.max_researcher_iterations
        
        while iteration_count < max_iterations:
            # Get model response
            response = await self.model.ainvoke(messages)
            messages.append(response)
            
            # Check if there are tool calls
            if response.tool_calls:
                # Execute tool calls
                tool_results = await self._execute_tools(response.tool_calls)
                messages.extend(tool_results)
                iteration_count += 1
            else:
                # No more tool calls, research is complete
                break
        
        # Compress research findings
        compressed_research = await self._compress_research(messages)
        
        # Extract raw notes
        raw_notes = self._extract_raw_notes(messages)
        
        return {
            "compressed_research": compressed_research,
            "raw_notes": raw_notes,
            "researcher_messages": messages
        }
    
    async def _execute_tools(self, tool_calls: List[Dict]) -> List[ToolMessage]:
        """Execute tool calls and return results."""
        tool_results = []
        
        for tool_call in tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            
            try:
                if tool_name == "tavily_search_tool":
                    # Execute search
                    results = tavily_search.search(
                        tool_args.get("query", ""),
                        tool_args.get("max_results")
                    )
                    observation = str(results)
                elif tool_name == "think_tool":
                    # Execute thinking
                    observation = think_tool.invoke(tool_args)
                else:
                    observation = f"Unknown tool: {tool_name}"
                
                tool_results.append(ToolMessage(
                    content=observation,
                    name=tool_name,
                    tool_call_id=tool_call["id"]
                ))
            
            except Exception as e:
                tool_results.append(ToolMessage(
                    content=f"Error executing {tool_name}: {str(e)}",
                    name=tool_name,
                    tool_call_id=tool_call["id"]
                ))
        
        return tool_results
    
    async def _compress_research(self, messages: List[BaseMessage]) -> str:
        """Compress research findings into a summary."""
        system_message = SystemMessage(content=format_prompt('compress_research_system'))
        human_message = HumanMessage(content=format_prompt('compress_research_human'))
        
        compress_messages = [system_message] + messages + [human_message]
        
        response = await self.compress_model.ainvoke(compress_messages)
        return response.content
    
    def _extract_raw_notes(self, messages: List[BaseMessage]) -> List[str]:
        """Extract raw notes from messages."""
        raw_notes = []
        
        for msg in filter_messages(messages, include_types=["tool", "ai"]):
            raw_notes.append(str(msg.content))
        
        return raw_notes


class SupervisorAgent:
    """Supervisor agent that coordinates multiple research agents."""
    
    def __init__(self):
        self.tools = get_supervisor_tools()
        self.model = get_model_with_tools('supervisor', tools=self.tools)
        self.research_agents = {}
    
    async def run_research(self, supervisor_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run the complete research workflow.
        
        Args:
            supervisor_state: Initial supervisor state
        
        Returns:
            Final research results
        """
        messages = supervisor_state.get("supervisor_messages", [])
        research_brief = supervisor_state.get("research_brief", "")
        
        # Initialize supervisor conversation
        system_prompt = format_prompt(
            'supervisor',
            research_brief=research_brief,
            max_concurrent_research_units=config.max_concurrent_researchers,
            max_researcher_iterations=config.max_researcher_iterations
        )
        
        supervisor_messages = [SystemMessage(content=system_prompt)] + messages
        
        # Supervision loop
        iteration_count = 0
        max_iterations = config.max_research_iterations
        
        while iteration_count < max_iterations:
            # Get supervisor decision
            response = await self.model.ainvoke(supervisor_messages)
            supervisor_messages.append(response)
            
            # Check if research is complete or max iterations reached
            if not response.tool_calls or iteration_count >= max_iterations:
                break
            
            # Execute supervisor tools
            tool_results = await self._execute_supervisor_tools(response.tool_calls)
            supervisor_messages.extend(tool_results)
            
            iteration_count += 1
        
        # Extract notes from tool messages
        notes = self._get_notes_from_tool_calls(supervisor_messages)
        
        return {
            "notes": notes,
            "supervisor_messages": supervisor_messages,
            "research_brief": research_brief
        }
    
    async def _execute_supervisor_tools(self, tool_calls: List[Dict]) -> List[ToolMessage]:
        """Execute supervisor tool calls."""
        tool_results = []
        research_tasks = []
        
        # Separate different types of tool calls
        for tool_call in tool_calls:
            tool_name = tool_call["name"]
            
            if tool_name == "conduct_research_tool":
                research_tasks.append(tool_call)
            elif tool_name == "think_tool":
                # Execute thinking immediately
                observation = think_tool.invoke(tool_call["args"])
                tool_results.append(ToolMessage(
                    content=observation,
                    name=tool_name,
                    tool_call_id=tool_call["id"]
                ))
            elif tool_name == "research_complete_tool":
                # Mark research as complete
                tool_results.append(ToolMessage(
                    content="Research marked as complete",
                    name=tool_name,
                    tool_call_id=tool_call["id"]
                ))
        
        # Execute research tasks in parallel
        if research_tasks:
            research_results = await self._execute_parallel_research(research_tasks)
            tool_results.extend(research_results)
        
        return tool_results
    
    async def _execute_parallel_research(self, research_tasks: List[Dict]) -> List[ToolMessage]:
        """Execute multiple research tasks in parallel."""
        # Create research agents for each task
        tasks = []
        for tool_call in research_tasks:
            research_topic = tool_call["args"]["research_topic"]
            agent = ResearchAgent()
            task = agent.conduct_research(research_topic)
            tasks.append((task, tool_call))
        
        # Wait for all research to complete
        results = []
        for task, tool_call in tasks:
            try:
                result = await task
                compressed_research = result.get("compressed_research", "Research completed with no findings")
                
                results.append(ToolMessage(
                    content=compressed_research,
                    name=tool_call["name"],
                    tool_call_id=tool_call["id"]
                ))
            except Exception as e:
                results.append(ToolMessage(
                    content=f"Research failed: {str(e)}",
                    name=tool_call["name"],
                    tool_call_id=tool_call["id"]
                ))
        
        return results
    
    def _get_notes_from_tool_calls(self, messages: List[BaseMessage]) -> List[str]:
        """Extract research notes from tool messages."""
        notes = []
        
        for msg in filter_messages(messages, include_types=["tool"]):
            if msg.name in ["conduct_research_tool"]:
                notes.append(msg.content)
        
        return notes


class ReportWriterAgent:
    """Agent responsible for generating final reports."""
    
    def __init__(self):
        self.model = get_model('writer')
    
    async def generate_report(self, research_brief: str, notes: List[str]) -> str:
        """
        Generate a comprehensive final report.
        
        Args:
            research_brief: The original research brief
            notes: List of research findings
        
        Returns:
            Formatted final report
        """
        # Combine all findings
        findings = "\n".join(notes)
        
        # Generate the final report
        prompt = format_prompt(
            'final_report',
            research_brief=research_brief,
            findings=findings
        )
        
        response = await self.model.ainvoke([HumanMessage(content=prompt)])
        
        return response.content

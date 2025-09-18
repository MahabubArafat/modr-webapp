"""
MODR Core Module
Contains the main research workflow and state definitions
"""

import operator
import asyncio
from typing import Optional, List, Sequence, TypedDict, Literal
from typing_extensions import Annotated

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage, ToolMessage
from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.graph.message import add_messages

from .config import config
from .models import get_model
from .agents import (
    ClarificationAgent,
    ResearchBriefAgent,
    SupervisorAgent,
    ReportWriterAgent
)


# ===== STATE DEFINITIONS =====

class AgentInputState(MessagesState):
    """Input state for the full agent - only contains messages from user input."""
    pass


class AgentState(MessagesState):
    """
    Main state for the full multi-agent research system.
    
    Extends MessagesState with additional fields for research coordination.
    """
    # Research brief generated from user conversation history
    research_brief: Optional[str] = None
    # Messages exchanged with the supervisor agent for coordination
    supervisor_messages: Annotated[Sequence[BaseMessage], add_messages] = []
    # Raw unprocessed research notes collected during the research phase
    raw_notes: Annotated[List[str], operator.add] = []
    # Processed and structured notes ready for report generation
    notes: Annotated[List[str], operator.add] = []
    # Final formatted research report
    final_report: Optional[str] = None


class SupervisorState(TypedDict):
    """
    State for the multi-agent research supervisor.
    
    Manages coordination between supervisor and research agents, tracking
    research progress and accumulating findings from multiple sub-agents.
    """
    # Messages exchanged with supervisor for coordination and decision-making
    supervisor_messages: Annotated[Sequence[BaseMessage], add_messages]
    # Detailed research brief that guides the overall research direction
    research_brief: str
    # Processed and structured notes ready for final report generation
    notes: Annotated[List[str], operator.add]
    # Counter tracking the number of research iterations performed
    research_iterations: int
    # Raw unprocessed research notes collected from sub-agent research
    raw_notes: Annotated[List[str], operator.add]


# ===== WORKFLOW NODES =====

async def clarify_with_user(state: AgentState):
    """
    Clarify user requirements and determine if more information is needed.
    
    This node analyzes the user's input and decides whether to ask clarifying
    questions or proceed to research brief generation.
    """
    clarification_agent = ClarificationAgent()
    
    # Get the current messages
    messages = state.get("messages", [])
    
    # Use the clarification agent to determine next steps
    result = await clarification_agent.process(messages)
    
    if result.get("need_clarification"):
        # Add clarification question to messages
        clarification_message = AIMessage(content=result["question"])
        
        return {
            "messages": [clarification_message]
        }
    else:
        # Proceed to research brief generation
        verification_message = AIMessage(content=result["verification"])
        
        return {
            "messages": [verification_message]
        }


async def write_research_brief(state: AgentState):
    """
    Generate a detailed research brief from the conversation history.
    
    This node takes the clarified user requirements and creates a structured
    research brief that guides the subsequent research activities.
    """
    brief_agent = ResearchBriefAgent()
    
    # Get the conversation history
    messages = state.get("messages", [])
    
    # Generate research brief
    research_brief = await brief_agent.generate_brief(messages)
    
    return {
        "research_brief": research_brief
    }


async def supervisor_subgraph(state: AgentState):
    """
    Execute the supervisor-coordinated research workflow.
    
    This node runs the multi-agent research process where a supervisor
    coordinates multiple research agents to gather comprehensive information.
    """
    supervisor_agent = SupervisorAgent()
    
    # Prepare supervisor state
    supervisor_state = {
        "supervisor_messages": [HumanMessage(content=state.get("research_brief", ""))],
        "research_brief": state.get("research_brief", ""),
        "notes": [],
        "research_iterations": 0,
        "raw_notes": []
    }
    
    # Run supervisor workflow
    result = await supervisor_agent.run_research(supervisor_state)
    
    return {
        "notes": result.get("notes", []),
        "raw_notes": result.get("raw_notes", [])
    }


async def final_report_generation(state: AgentState):
    """
    Generate the final comprehensive research report.
    
    This node synthesizes all research findings into a well-structured,
    comprehensive final report.
    """
    report_writer = ReportWriterAgent()
    
    # Get research findings
    research_brief = state.get("research_brief", "")
    notes = state.get("notes", [])
    
    # Generate final report
    final_report = await report_writer.generate_report(research_brief, notes)
    
    return {
        "final_report": final_report,
        "messages": [AIMessage(content=f"Research completed! Here is your comprehensive report:\n\n{final_report}")]
    }


# ===== GRAPH CONSTRUCTION =====

def create_research_workflow() -> StateGraph:
    """
    Create and return the complete MODR research workflow.
    
    Returns:
        StateGraph: The compiled research workflow
    """
    # Build the overall workflow
    workflow_builder = StateGraph(AgentState, input_schema=AgentInputState)
    
    # Add workflow nodes
    workflow_builder.add_node("clarify_with_user", clarify_with_user)
    workflow_builder.add_node("write_research_brief", write_research_brief)
    workflow_builder.add_node("supervisor_subgraph", supervisor_subgraph)
    workflow_builder.add_node("final_report_generation", final_report_generation)
    
    # Add workflow edges - create a simple linear flow for now
    workflow_builder.add_edge(START, "clarify_with_user")
    workflow_builder.add_edge("clarify_with_user", "write_research_brief")
    workflow_builder.add_edge("write_research_brief", "supervisor_subgraph")
    workflow_builder.add_edge("supervisor_subgraph", "final_report_generation")
    workflow_builder.add_edge("final_report_generation", END)
    
    # Compile the workflow
    return workflow_builder.compile()


# Global workflow instance
research_workflow = create_research_workflow()

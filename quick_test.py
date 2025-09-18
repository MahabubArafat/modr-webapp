#!/usr/bin/env python3
"""
Quick test with simple query to verify workflow completion
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

async def quick_test():
    """Quick test with simple query."""
    from src.core import research_workflow, AgentInputState
    from langchain_core.messages import HumanMessage
    
    print("🧪 Quick workflow test...")
    
    # Simple test query
    query = "What is Python?"
    print(f"📝 Testing with: '{query}'")
    
    input_state = AgentInputState(messages=[HumanMessage(content=query)])
    
    try:
        print("⚡ Running workflow (30 second timeout)...")
        result = await asyncio.wait_for(
            research_workflow.ainvoke(input_state), 
            timeout=30
        )
        
        print(f"✅ Workflow completed!")
        print(f"📊 Result keys: {list(result.keys())}")
        
        if 'final_report' in result:
            print(f"🎉 Final report generated! Length: {len(result['final_report'])} chars")
            print(f"📄 Preview: {result['final_report'][:200]}...")
        else:
            print(f"❌ No final_report in result")
            
    except asyncio.TimeoutError:
        print(f"⏰ Workflow timed out after 30 seconds")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(quick_test())

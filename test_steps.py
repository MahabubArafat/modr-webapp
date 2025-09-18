#!/usr/bin/env python3
"""
Step-by-step workflow test to identify bottlenecks
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

async def test_step_by_step():
    """Test each workflow step individually."""
    from src.core import AgentInputState, clarify_with_user, write_research_brief
    from langchain_core.messages import HumanMessage
    
    print("🧪 Step-by-step workflow test...")
    
    query = "What is Python programming language?"
    input_state = AgentInputState(messages=[HumanMessage(content=query)])
    
    print(f"📝 Testing query: '{query}'")
    
    # Test Step 1: Clarification
    print("\n🔄 Step 1: Testing clarification...")
    try:
        result1 = await asyncio.wait_for(clarify_with_user(input_state), timeout=10)
        print(f"✅ Clarification completed")
        print(f"📊 Result keys: {list(result1.keys())}")
        
        # Update state
        state = dict(input_state)
        state.update(result1)
        
    except asyncio.TimeoutError:
        print("⏰ Clarification timed out")
        return
    except Exception as e:
        print(f"❌ Clarification failed: {e}")
        return
    
    # Test Step 2: Research Brief
    print("\n🔄 Step 2: Testing research brief...")
    try:
        result2 = await asyncio.wait_for(write_research_brief(state), timeout=15)
        print(f"✅ Research brief completed")
        print(f"📊 Result keys: {list(result2.keys())}")
        
        # Update state
        state.update(result2)
        
    except asyncio.TimeoutError:
        print("⏰ Research brief timed out")
        return
    except Exception as e:
        print(f"❌ Research brief failed: {e}")
        return
    
    print(f"\n🎉 First two steps completed successfully!")
    print(f"📊 Final state keys: {list(state.keys())}")

if __name__ == "__main__":
    asyncio.run(test_step_by_step())

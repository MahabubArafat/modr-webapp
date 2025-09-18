#!/usr/bin/env python3
"""
Debug script to test MODR workflow execution
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

async def test_workflow():
    """Test the MODR workflow with debugging."""
    from src.core import research_workflow, AgentInputState
    from langchain_core.messages import HumanMessage
    from src.config import config
    
    print("🔧 Testing MODR workflow execution...")
    
    # Validate config first
    validation = config.validate_config()
    print(f"📋 Config validation: {validation}")
    
    if not validation['valid']:
        print("❌ Configuration is invalid!")
        for error in validation['errors']:
            print(f"  - {error}")
        return
    
    print(f"✅ Configuration is valid")
    print(f"🔑 OpenAI API key present: {bool(config.openai_api_key and len(config.openai_api_key) > 10)}")
    print(f"🔍 Tavily API key present: {bool(config.tavily_api_key and len(config.tavily_api_key) > 10)}")
    
    # Create test input
    query = "best coffee shops in dhaka"
    print(f"\n🧪 Testing query: '{query}'")
    
    input_state = AgentInputState(messages=[HumanMessage(content=query)])
    
    try:
        print("⚡ Running workflow...")
        result = await research_workflow.ainvoke(input_state)
        
        print(f"\n📊 Workflow result type: {type(result)}")
        print(f"📊 Workflow result keys: {list(result.keys()) if isinstance(result, dict) else 'Not a dict'}")
        
        if isinstance(result, dict):
            for key, value in result.items():
                print(f"  {key}: {type(value)} - {str(value)[:100]}{'...' if len(str(value)) > 100 else ''}")
        
        # Check for final report
        if 'final_report' in result:
            print(f"\n✅ Final report found:")
            print(f"📄 Report length: {len(result['final_report'])} characters")
            print(f"📄 Report preview: {result['final_report'][:200]}...")
        else:
            print(f"\n❌ No 'final_report' key found in result")
            
    except Exception as e:
        print(f"❌ Workflow execution failed: {e}")
        import traceback
        traceback.print_exc()

async def main():
    """Main test function."""
    print("🚀 MODR Workflow Debug Test")
    print("=" * 50)
    
    await test_workflow()

if __name__ == "__main__":
    asyncio.run(main())

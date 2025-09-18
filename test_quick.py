#!/usr/bin/env python3
"""
Quick test script to verify MODR restructured setup
"""

import sys
import asyncio
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

async def test_imports():
    """Test all major imports work correctly."""
    print("🔍 Testing imports...")
    
    try:
        from src.config import config
        print("✅ Config import successful")
        
        from src.models import get_model
        print("✅ Models import successful")
        
        from src.tools import TavilySearchTool
        print("✅ Tools import successful")
        
        from src.prompts import PROMPTS
        print("✅ Prompts import successful")
        
        from src.agents import ClarificationAgent, ResearchBriefAgent
        print("✅ Agents import successful")
        
        from src.core import research_workflow
        print("✅ Core workflow import successful")
        
        from src.ui.cli import MODRCliApp
        print("✅ CLI import successful")
        
        from src.ui.gui import MODRGuiApp
        print("✅ GUI import successful")
        
        print("\n🎉 All imports successful!")
        return True
        
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

def test_config():
    """Test configuration loading."""
    print("\n🔧 Testing configuration...")
    
    try:
        from src.config import config
        
        # Test some basic config access
        print(f"📝 Default model: {config.default_model}")
        print(f"🔧 Max research iterations: {config.max_research_iterations}")
        print(f"📊 Max search results: {config.max_search_results}")
        
        print("✅ Configuration test successful!")
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_workflow_creation():
    """Test workflow creation."""
    print("\n🔄 Testing workflow creation...")
    
    try:
        from src.core import create_research_workflow
        
        workflow = create_research_workflow()
        print(f"✅ Workflow created successfully: {type(workflow)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Workflow creation failed: {e}")
        return False

async def main():
    """Run all tests."""
    print("🚀 MODR Quick Test Suite")
    print("=" * 50)
    
    tests = [
        test_imports(),
        test_config(),
        test_workflow_creation(),
    ]
    
    # Wait for async tests
    results = []
    for test in tests:
        if asyncio.iscoroutine(test):
            result = await test
        else:
            result = test
        results.append(result)
    
    success_count = sum(results)
    total_count = len(results)
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {success_count}/{total_count} passed")
    
    if success_count == total_count:
        print("🎉 All tests passed! MODR is ready to use.")
        return 0
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)

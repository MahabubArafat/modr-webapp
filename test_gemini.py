#!/usr/bin/env python3
"""
Test script to verify Gemini 2.0 Flash configuration
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_gemini_config():
    """Test Gemini configuration and model loading."""
    print("🧪 Testing Gemini 2.0 Flash Configuration")
    print("=" * 50)
    
    # Test config loading
    try:
        from src.config import config
        print(f"✅ Config loaded successfully")
        print(f"📝 Default model: {config.default_model}")
        print(f"🔑 Google API key present: {bool(config.google_api_key and len(config.google_api_key) > 10)}")
        print(f"🔍 Tavily API key present: {bool(config.tavily_api_key and len(config.tavily_api_key) > 10)}")
        
        # Validate config
        validation = config.validate_config()
        print(f"\n📋 Config validation: {validation}")
        
        if validation['valid']:
            print("✅ Configuration is valid for Gemini models!")
        else:
            print("❌ Configuration validation failed:")
            for error in validation['errors']:
                print(f"  - {error}")
                
        if validation['warnings']:
            print("⚠️ Warnings:")
            for warning in validation['warnings']:
                print(f"  - {warning}")
        
    except Exception as e:
        print(f"❌ Config test failed: {e}")
        return False
    
    # Test model loading (if Google API key is available)
    if config.google_api_key and config.google_api_key != 'your_google_api_key_here':
        print(f"\n🤖 Testing Gemini model loading...")
        try:
            from src.models import get_model
            model = get_model('default')
            print(f"✅ Gemini model loaded successfully: {type(model)}")
            
            # Test a simple completion
            print(f"🧪 Testing simple completion...")
            response = model.invoke([{"role": "user", "content": "Say 'Hello from Gemini!' and nothing else."}])
            print(f"📤 Model response: {response.content}")
            print(f"✅ Gemini 2.0 Flash is working correctly!")
            
        except Exception as e:
            print(f"❌ Model test failed: {e}")
            print(f"💡 Make sure your Google API key is valid and has access to Gemini models")
            return False
    else:
        print(f"\n⚠️ Google API key not configured - skipping model test")
        print(f"💡 Add your Google API key to .env file to test model functionality")
    
    return True

if __name__ == "__main__":
    success = test_gemini_config()
    if success:
        print(f"\n🎉 Gemini configuration test completed!")
    else:
        print(f"\n❌ Some tests failed - check configuration")
        sys.exit(1)

#!/usr/bin/env python3
"""
MODR Complete Setup Assistant
Comprehensive setup for the restructured MODR system
"""

import os
import sys
import subprocess
from pathlib import Path
import shutil

def run_command(command, description, check=True):
    """Run a command and handle errors."""
    print(f"📦 {description}...")
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            check=check
        )
        
        if result.returncode == 0:
            print(f"✅ {description} completed successfully")
            return True
        else:
            print(f"❌ {description} failed: {result.stderr}")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        return False

def check_python_version():
    """Check if Python version is compatible."""
    print("🐍 Checking Python version...")
    
    version = sys.version_info
    if version.major == 3 and version.minor >= 10:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} is not compatible (requires Python ≥3.10)")
        return False

def setup_environment():
    """Set up the Python environment."""
    print("\n🔧 Setting up environment...")
    
    # Check if uv is available
    if shutil.which('uv'):
        print("📦 Found uv, using for package management")
        return run_command("uv sync", "Installing dependencies with uv")
    else:
        print("📦 uv not found, using pip")
        
        # Check if virtual environment exists
        venv_path = Path(".venv")
        if not venv_path.exists():
            print("⚠️  No virtual environment found. Creating one...")
            if not run_command("python -m venv .venv", "Creating virtual environment"):
                return False
        
        # Activate and install dependencies
        if os.name == 'nt':  # Windows
            activate_cmd = ".venv\\Scripts\\activate"
        else:  # Unix/Linux/macOS
            activate_cmd = "source .venv/bin/activate"
            
        install_cmd = f"{activate_cmd} && pip install -e ."
        return run_command(install_cmd, "Installing dependencies with pip")

def setup_config():
    """Set up configuration files."""
    print("\n⚙️ Setting up configuration...")
    
    env_sample = Path(".env.sample")
    env_file = Path(".env")
    
    if env_sample.exists() and not env_file.exists():
        shutil.copy(env_sample, env_file)
        print("✅ Created .env file from .env.sample")
        print("📝 Please edit .env file to add your API keys")
        return True
    elif env_file.exists():
        print("✅ .env file already exists")
        return True
    else:
        print("⚠️ .env.sample file not found, creating basic .env template")
        
        env_template = """# MODR Environment Configuration
# Add your API keys here

# OpenAI API Key (required)
OPENAI_API_KEY=your_openai_api_key_here

# Tavily API Key (required for web search)
TAVILY_API_KEY=your_tavily_api_key_here

# Optional: Anthropic API Key (for Claude models)
# ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Model Configuration (optional - defaults will be used)
# MODR_DEFAULT_MODEL=openai:gpt-4o
# MODR_SUMMARIZATION_MODEL=openai:gpt-4o-mini
# MODR_WRITER_MODEL=openai:gpt-4o

# Research Configuration (optional)
# MODR_MAX_RESEARCH_ITERATIONS=6
# MODR_MAX_SEARCH_RESULTS=5
"""
        
        env_file.write_text(env_template)
        print("✅ Created .env template file")
        print("📝 Please edit .env file to add your API keys")
        return True

def create_directories():
    """Create necessary directories."""
    print("\n📁 Creating directories...")
    
    dirs = ["reports", "logs", "files"]
    
    for dir_name in dirs:
        dir_path = Path(dir_name)
        dir_path.mkdir(exist_ok=True)
        print(f"✅ Created {dir_name}/ directory")
    
    return True

def test_installation():
    """Test the installation."""
    print("\n🧪 Testing installation...")
    
    # Use the virtual environment if it exists
    if os.name == 'nt':  # Windows
        python_cmd = ".venv\\Scripts\\python"
    else:  # Unix/Linux/macOS
        python_cmd = ".venv/bin/python"
    
    # Fallback to system python if venv doesn't exist
    if not Path(python_cmd).exists():
        python_cmd = "python"
    
    # Create a temporary test file
    test_file = Path("temp_test.py")
    test_script = """
import sys
import os
sys.path.insert(0, "src")

try:
    from src.config import config
    print("Config import successful")
    
    from src.core import research_workflow
    print("Core workflow import successful") 
    
    from src.ui.cli import MODRCliApp
    print("CLI import successful")
    
    from src.ui.gui import MODRGuiApp
    print("GUI import successful")
    
    print("All core imports successful!")
    
except Exception as e:
    print("Import failed:", str(e))
    import traceback
    traceback.print_exc()
    sys.exit(1)
"""
    
    try:
        # Write test script to file
        test_file.write_text(test_script)
        
        # Run the test
        result = run_command(f"{python_cmd} temp_test.py", "Testing MODR imports", check=False)
        
        # Clean up
        test_file.unlink()
        
        return result
        
    except Exception as e:
        print(f"❌ Test setup failed: {e}")
        if test_file.exists():
            test_file.unlink()
        return False

def main():
    """Main setup function."""
    print("🚀 MODR Complete Setup Assistant")
    print("=" * 60)
    print("Setting up the restructured MODR system...")
    
    # Check Python version
    if not check_python_version():
        print("\n❌ Setup failed: Incompatible Python version")
        print("Please install Python 3.10 or higher")
        return 1
    
    # Setup steps
    steps = [
        ("Environment Setup", setup_environment),
        ("Configuration Setup", setup_config),
        ("Directory Creation", create_directories),
        ("Installation Test", test_installation),
    ]
    
    success_count = 0
    for step_name, step_func in steps:
        print(f"\n🔄 Step {success_count + 1}/{len(steps)}: {step_name}")
        if step_func():
            success_count += 1
        else:
            print(f"❌ Failed at step: {step_name}")
            break
    
    print("\n" + "=" * 60)
    
    if success_count == len(steps):
        print("🎉 MODR setup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Edit .env file and add your API keys:")
        print("   - OPENAI_API_KEY=your_openai_key")
        print("   - TAVILY_API_KEY=your_tavily_key")
        print("   - ANTHROPIC_API_KEY=your_anthropic_key (optional)")
        
        print("\n2. Test the installation:")
        print("   python modr_main.py --help")
        
        print("\n3. Run MODR:")
        print("   python modr_main.py cli                    # CLI interface")
        print("   python modr_main.py gui                    # GUI interface")
        print("   python modr_main.py cli \"research topic\"  # Direct research")
        
        print("\n🔗 Get API keys:")
        print("   OpenAI: https://platform.openai.com/api-keys")
        print("   Tavily: https://app.tavily.com/")
        print("   Anthropic: https://console.anthropic.com/")
        
        print("\n🆘 Need help?")
        print("   Run: python test_quick.py              # Quick system test")
        print("   Run: python demo_workflow.py           # Workflow demo")
        
        return 0
    else:
        print(f"❌ Setup failed at step {success_count + 1}/{len(steps)}")
        print("Please check the errors above and try again")
        print("\n🆘 Troubleshooting:")
        print("- Ensure Python 3.10+ is installed")
        print("- Check that you have write permissions in this directory")
        print("- Try running with administrator/sudo if needed")
        return 1

if __name__ == "__main__":
    sys.exit(main())

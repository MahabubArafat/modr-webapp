"""
MODR Configuration Module
Handles all configuration from environment variables and settings
"""

import os
from pathlib import Path
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class MODRConfig:
    """Configuration class for MODR system."""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.parent.absolute()
        self._load_config()
    
    def _load_config(self):
        """Load configuration from environment variables."""
        
        # API Keys
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        self.tavily_api_key = os.getenv('TAVILY_API_KEY')
        self.anthropic_api_key = os.getenv('ANTHROPIC_API_KEY')
        self.google_api_key = os.getenv('GOOGLE_API_KEY')
        
        # Model Configuration - Using Gemini 2.0 Flash
        self.default_model = os.getenv('MODR_DEFAULT_MODEL', 'google_genai:gemini-2.0-flash-exp')
        self.summarization_model = os.getenv('MODR_SUMMARIZATION_MODEL', 'google_genai:gemini-2.0-flash-exp')
        self.writer_model = os.getenv('MODR_WRITER_MODEL', 'google_genai:gemini-2.0-flash-exp')
        self.compress_model = os.getenv('MODR_COMPRESS_MODEL', 'google_genai:gemini-2.0-flash-exp')
        self.supervisor_model = os.getenv('MODR_SUPERVISOR_MODEL', 'google_genai:gemini-2.0-flash-exp')
        
        # Model Parameters
        self.default_temperature = float(os.getenv('MODR_DEFAULT_TEMPERATURE', '0.0'))
        self.max_tokens = int(os.getenv('MODR_MAX_TOKENS', '12000'))
        self.writer_max_tokens = int(os.getenv('MODR_WRITER_MAX_TOKENS', '12000'))
        
        # Research Configuration
        self.max_search_results = int(os.getenv('MODR_MAX_SEARCH_RESULTS', '3'))
        self.max_research_iterations = int(os.getenv('MODR_MAX_RESEARCH_ITERATIONS', '3'))
        self.max_concurrent_researchers = int(os.getenv('MODR_MAX_CONCURRENT_RESEARCHERS', '2'))
        self.max_researcher_iterations = int(os.getenv('MODR_MAX_RESEARCHER_ITERATIONS', '3'))
        
        # File Paths
        self.reports_dir = self.project_root / 'reports'
        self.files_dir = self.project_root / 'files'
        self.logs_dir = self.project_root / 'logs'
        
        # MCP Configuration
        self.mcp_filesystem_enabled = os.getenv('MODR_MCP_FILESYSTEM_ENABLED', 'true').lower() == 'true'
        self.mcp_files_path = os.getenv('MODR_MCP_FILES_PATH', str(self.files_dir))
        
        # UI Configuration
        self.gui_window_width = int(os.getenv('MODR_GUI_WINDOW_WIDTH', '1200'))
        self.gui_window_height = int(os.getenv('MODR_GUI_WINDOW_HEIGHT', '800'))
        self.cli_max_width = int(os.getenv('MODR_CLI_MAX_WIDTH', '120'))
        
        # Logging Configuration
        self.log_level = os.getenv('MODR_LOG_LEVEL', 'INFO')
        self.log_file = os.getenv('MODR_LOG_FILE', str(self.logs_dir / 'modr.log'))
        
        # Debug Configuration
        self.debug_mode = os.getenv('MODR_DEBUG_MODE', 'false').lower() == 'true'
        self.verbose_output = os.getenv('MODR_VERBOSE_OUTPUT', 'false').lower() == 'true'
    
    def validate_config(self) -> Dict[str, Any]:
        """Validate configuration and return validation results."""
        validation_results = {
            'valid': True,
            'warnings': [],
            'errors': []
        }
        
        # Check required API keys - now Google API key is primary
        if not self.google_api_key or self.google_api_key == 'your_google_api_key_here':
            validation_results['errors'].append('Google API key is required for Gemini models')
            validation_results['valid'] = False
        
        if not self.tavily_api_key or self.tavily_api_key == 'your_tavily_api_key_here':
            validation_results['errors'].append('Tavily API key is required')
            validation_results['valid'] = False
        
        # Check optional configurations
        if not self.openai_api_key:
            validation_results['warnings'].append('OpenAI API key not set (GPT models will not be available)')
            
        if not self.anthropic_api_key:
            validation_results['warnings'].append('Anthropic API key not set (Claude models will not be available)')
        
        # Validate numeric ranges
        if self.max_research_iterations < 1:
            validation_results['errors'].append('max_research_iterations must be at least 1')
            validation_results['valid'] = False
        
        if self.max_concurrent_researchers < 1:
            validation_results['errors'].append('max_concurrent_researchers must be at least 1')
            validation_results['valid'] = False
        
        # Create necessary directories
        try:
            self.reports_dir.mkdir(exist_ok=True)
            self.files_dir.mkdir(exist_ok=True)
            self.logs_dir.mkdir(exist_ok=True)
        except Exception as e:
            validation_results['errors'].append(f'Failed to create directories: {e}')
            validation_results['valid'] = False
        
        return validation_results
    
    def get_model_config(self, model_type: str = 'default') -> Dict[str, Any]:
        """Get model configuration for a specific model type."""
        model_configs = {
            'default': {
                'model': self.default_model,
                'temperature': self.default_temperature,
                'max_tokens': self.max_tokens
            },
            'summarization': {
                'model': self.summarization_model,
                'temperature': self.default_temperature
            },
            'writer': {
                'model': self.writer_model,
                'max_tokens': self.writer_max_tokens
            },
            'compress': {
                'model': self.compress_model,
                'max_tokens': self.max_tokens
            },
            'supervisor': {
                'model': self.supervisor_model,
                'temperature': self.default_temperature
            }
        }
        
        return model_configs.get(model_type, model_configs['default'])
    
    def get_mcp_config(self) -> Dict[str, Any]:
        """Get MCP (Model Context Protocol) configuration."""
        if not self.mcp_filesystem_enabled:
            return {}
        
        return {
            "filesystem": {
                "command": "npx",
                "args": [
                    "-y",
                    "@modelcontextprotocol/server-filesystem",
                    str(self.mcp_files_path)
                ],
                "transport": "stdio"
            }
        }
    
    def __str__(self) -> str:
        """String representation of configuration."""
        return f"MODRConfig(model={self.default_model}, max_iterations={self.max_research_iterations})"


# Global configuration instance
config = MODRConfig()

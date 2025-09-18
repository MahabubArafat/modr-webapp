"""
MODR Models Module
Handles model initialization and configuration
"""

from typing import Dict, Any, Optional
from langchain.chat_models import init_chat_model

from .config import config


def get_model(model_type: str = 'default', **kwargs):
    """
    Get a configured model instance.
    
    Args:
        model_type: Type of model to get ('default', 'summarization', 'writer', etc.)
        **kwargs: Additional configuration to override defaults
    
    Returns:
        Configured model instance
    """
    model_config = config.get_model_config(model_type)
    
    # Merge with any additional kwargs
    final_config = {**model_config, **kwargs}
    
    # Initialize and return the model
    return init_chat_model(**final_config)


def get_model_with_tools(model_type: str = 'default', tools=None, **kwargs):
    """
    Get a model instance with tools bound.
    
    Args:
        model_type: Type of model to get
        tools: Tools to bind to the model
        **kwargs: Additional configuration
    
    Returns:
        Model instance with tools bound
    """
    model = get_model(model_type, **kwargs)
    
    if tools:
        return model.bind_tools(tools)
    
    return model


class ModelManager:
    """Manages model instances and caching."""
    
    def __init__(self):
        self._models = {}
    
    def get_model(self, model_type: str = 'default', use_cache: bool = True) -> Any:
        """Get a model instance, optionally using cache."""
        if use_cache and model_type in self._models:
            return self._models[model_type]
        
        model = get_model(model_type)
        
        if use_cache:
            self._models[model_type] = model
        
        return model
    
    def clear_cache(self):
        """Clear the model cache."""
        self._models.clear()


# Global model manager instance
model_manager = ModelManager()

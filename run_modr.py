#!/usr/bin/env python3
"""Simple script to run MODR with proper path setup."""

import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# Import and run the MODR module
from new_implementation.MODR import *


# How to run it :    PYTHONPATH=. uv run new_implementation/MODR.py 

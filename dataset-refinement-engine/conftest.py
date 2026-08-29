"""
conftest.py

Pytest configuration file — automatically loaded by pytest before any test.

Purpose:
    Adds the src/ directory to Python's module search path so that
    test files can import modules like:
        from preprocessing import clean_sentence
    without needing sys.path tricks inside each test file.

This is the standard pytest-recommended approach.
"""

import sys
import os

# Add src/ to the path so all test files can import from it
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

"""Fragaria - Advanced Chain of Thought (CoT) Reasoning Package"""

from importlib.metadata import version as _distribution_version

from .core import FragariaCore, analyze_problem

__version__ = _distribution_version("fragaria")
__author__ = "Dipankar Sarkar"
__email__ = "25072+dipankar@users.noreply.github.com"

__all__ = ["FragariaCore", "analyze_problem"]

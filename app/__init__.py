"""
GitInsight AI Service Module

This package contains the AI/ML components for repository analysis and insights generation.
"""

from app.ai_service import RepoAnalysis, analyze_repository, format_analysis_output

__all__ = ["RepoAnalysis", "analyze_repository", "format_analysis_output"]
__version__ = "0.1.0"

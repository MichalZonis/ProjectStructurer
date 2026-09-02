"""
AI Core Module for GitInsight - Repository Analysis Service

This module provides functionality to analyze GitHub repositories using Google's
Gemini AI model. It generates comprehensive analysis including summaries, architecture
diagrams, code quality assessments, and README documentation.

Author: GitInsight Team
Module: AI Core (Week 1)
"""

import json
import os
from typing import Optional

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field, ConfigDict


# ============================================================================
# Pydantic Schema Definition
# ============================================================================

class RepoAnalysis(BaseModel):
    """
    Schema for repository analysis results.

    This Pydantic model defines the structure for AI-generated repository analysis
    output, ensuring type-safe and validated data across the application.

    Attributes:
        summary: High-level summary of the repository project and core tech stack.
        architecture_mermaid: Valid Mermaid.js diagram definition representing
            the project architecture (flowcharts, sequence diagrams, etc.).
        code_smells: List of 3-5 actionable code quality improvements.
        generated_readme: Comprehensive, well-structured README.md in Markdown format.
    """

    summary: str = Field(
        ...,
        description="High-level summary of the repository project and core tech stack",
        min_length=50,
        max_length=2000,
    )
    architecture_mermaid: str = Field(
        ...,
        description="Valid Mermaid.js diagram definition representing project architecture",
        min_length=20,
    )
    code_smells: list[str] = Field(
        ...,
        description="List of 3-5 actionable code quality improvements",
        min_items=3,
        max_items=5,
    )
    generated_readme: str = Field(
        ...,
        description="Comprehensive, well-structured README.md file in Markdown format",
        min_length=200,
    )

    model_config = ConfigDict(json_schema_extra={})


# ============================================================================
# System Instructions & Prompt Templates
# ============================================================================

SYSTEM_INSTRUCTION = """
You are a Senior Software Architect with 15+ years of experience analyzing codebases, 
designing scalable systems, and identifying technical patterns.

Your expertise includes:
- System architecture and design patterns
- Code quality assessment and best practices
- Technology stack evaluation
- Technical documentation

When analyzing repositories, provide insightful, actionable analysis that helps 
development teams improve their codebase quality and architecture.
""".strip()


def create_analysis_prompt(file_contents: dict[str, str]) -> str:
    """
    Create a detailed prompt for repository analysis.

    Args:
        file_contents: Dictionary mapping file paths to their contents.

    Returns:
        Formatted prompt string for the Gemini model.
    """
    file_summary = "\n".join(
        [f"**{path}**:\n```\n{content[:500]}{'...' if len(content) > 500 else ''}\n```"
         for path, content in list(file_contents.items())[:10]]
    )

    prompt = f"""
Analyze the following repository structure and provide a comprehensive analysis.

## Repository Files:
{file_summary}

## Analysis Requirements:

1. **Summary**: Provide a 2-3 sentence high-level overview of the project, including:
   - Project purpose and domain
   - Core technology stack
   - Key architectural components

2. **Architecture**: Create a Mermaid.js diagram showing:
   - Component relationships
   - Data flow between modules
   - External dependencies
   
   Output only the Mermaid diagram code without markdown code fences.
   Example format: graph TD;
                    A[Component A] --> B[Component B]

3. **Code Smells**: Identify 3-5 specific, actionable improvements:
   - Be specific about locations and what to improve
   - Prioritize by impact
   - Each item should be a concrete recommendation

4. **README**: Generate a professional README.md including:
   - Project title and description
   - Features
   - Tech stack
   - Installation instructions
   - Usage examples
   - Architecture overview
   - Contributing guidelines
   - License information

Ensure your output is valid JSON conforming to the RepoAnalysis schema.
""".strip()

    return prompt


# ============================================================================
# Repository Analysis Function
# ============================================================================

def analyze_repository(file_contents: dict[str, str]) -> RepoAnalysis:
    """
    Analyze a repository using Google's Gemini AI model.

    This function takes repository file contents and generates a comprehensive
    analysis including project summary, architecture diagram, code quality assessment,
    and README documentation using structured output with Gemini API.

    Args:
        file_contents: Dictionary mapping file paths to their contents.
                      Example: {"src/main.py": "print('hello')", "README.md": "..."}

    Returns:
        RepoAnalysis: Structured analysis result containing summary, architecture,
                     code smells, and generated README.

    Raises:
        ValueError: If file_contents is empty or API key is not configured.
        Exception: If API call fails or response doesn't match schema.

    Example:
        >>> files = {
        ...     "main.py": "def hello(): pass",
        ...     "config.yaml": "version: 1.0"
        ... }
        >>> result = analyze_repository(files)
        >>> print(result.summary)
    """
    # Validate input
    if not file_contents:
        raise ValueError("file_contents cannot be empty. Provide at least one file.")

    # Load environment variables
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found in environment variables. "
            "Please set it in your .env file or environment."
        )

    # Initialize Gemini client
    client = genai.Client(api_key=api_key)

    # Create analysis prompt
    prompt = create_analysis_prompt(file_contents)

    # Call Gemini API with structured output
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=genai.types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            response_mime_type="application/json",
            response_schema=RepoAnalysis,
            temperature=0.2,  # Low temperature for reproducible outputs
        ),
    )

    # Parse and validate response
    response_text = response.text
    analysis_data = json.loads(response_text)
    analysis = RepoAnalysis(**analysis_data)

    return analysis


# ============================================================================
# Utility Functions
# ============================================================================

def format_analysis_output(analysis: RepoAnalysis) -> str:
    """
    Format RepoAnalysis object into a readable string output.

    Args:
        analysis: RepoAnalysis object to format.

    Returns:
        Formatted string representation of the analysis.
    """
    output = f"""
╔════════════════════════════════════════════════════════════════╗
║              REPOSITORY ANALYSIS REPORT                        ║
╚════════════════════════════════════════════════════════════════╝

📋 SUMMARY
──────────────────────────────────────────────────────────────────
{analysis.summary}

🏗️  ARCHITECTURE
──────────────────────────────────────────────────────────────────
{analysis.architecture_mermaid}

⚠️  CODE SMELLS & IMPROVEMENTS
──────────────────────────────────────────────────────────────────
"""
    for i, smell in enumerate(analysis.code_smells, 1):
        output += f"{i}. {smell}\n"

    output += f"""
📖 GENERATED README
──────────────────────────────────────────────────────────────────
{analysis.generated_readme}

╚════════════════════════════════════════════════════════════════╝
"""
    return output


if __name__ == "__main__":
    # Example usage
    sample_files = {
        "main.py": "def hello():\n    print('Hello, World!')",
        "config.yaml": "app:\n  name: MyApp\n  version: 1.0.0",
    }

    try:
        result = analyze_repository(sample_files)
        print(format_analysis_output(result))
    except ValueError as e:
        print(f"Configuration Error: {e}")
    except Exception as e:
        print(f"Analysis Error: {e}")

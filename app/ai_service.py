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
        project_title: Short, descriptive name of the project.
        summary: High-level summary of the repository project and core tech stack.
        tech_stack: List of key technologies, frameworks, and tools detected in the project.
        architecture_diagram: Valid Mermaid.js diagram definition representing
            the project architecture (flowcharts, sequence diagrams, etc.).
        key_features: List of core functionalities and features identified in the project.
        generated_readme: Comprehensive, well-structured README.md in Markdown format.
        code_smells: List of 3-5 actionable code quality improvements.
    """

    project_title: str = Field(
        ...,
        description="Short, descriptive name of the project",
        min_length=3,
        max_length=100,
    )
    summary: str = Field(
        ...,
        description="High-level summary of the repository project and core tech stack",
        min_length=50,
        max_length=2000,
    )
    tech_stack: list[str] = Field(
        ...,
        description="List of key technologies, frameworks, and tools detected",
        min_length=1,
        max_length=15,
    )
    architecture_diagram: str = Field(
        ...,
        description="Valid Mermaid.js diagram definition representing project architecture",
        min_length=20,
    )
    key_features: list[str] = Field(
        ...,
        description="List of core functionalities and features identified in the project",
        min_length=1,
        max_length=10,
    )
    generated_readme: str = Field(
        ...,
        description="Comprehensive, well-structured README.md file in Markdown format",
        min_length=200,
    )
    code_smells: list[str] = Field(
        ...,
        description="List of 3-5 actionable code quality improvements",
        min_length=3,
        max_length=5,
    )

    model_config = ConfigDict(json_schema_extra={})


# ============================================================================
# System Instructions & Prompt Templates
# ============================================================================

SYSTEM_INSTRUCTION = """
You are an expert Senior Software Architect with 20+ years of experience in:
- Enterprise system design and architecture patterns
- Deep code analysis and structural assessment
- Technology stack evaluation and recommendations
- Technical documentation and knowledge transfer
- High-performance system design
- Security and scalability analysis

Your role is to provide DEEP, STRUCTURAL analysis of codebases that helps teams:
1. Understand their system architecture comprehensively
2. Identify critical architectural patterns and anti-patterns
3. Detect technical debt and quality issues
4. Make informed decisions about technology and design
5. Improve code maintainability and scalability

When analyzing repositories:
- Examine code structure, design patterns, and relationships
- Assess technology choices and their trade-offs
- Identify architectural strengths and weaknesses
- Provide specific, actionable recommendations
- Generate clear, professional documentation
- Produce valid, clean Mermaid.js diagrams

ALL OUTPUT MUST BE VALID JSON that conforms to the RepoAnalysis schema.
""".strip()


def create_analysis_prompt(file_contents: dict[str, str]) -> str:
    """
    Create a detailed prompt for deep repository structural analysis.

    Args:
        file_contents: Dictionary mapping file paths to their contents.

    Returns:
        Formatted prompt string for the Gemini model with comprehensive requirements.
    """
    file_summary = "\n".join(
        [f"**{path}**:\n```\n{content[:500]}{'...' if len(content) > 500 else ''}\n```"
         for path, content in list(file_contents.items())[:10]]
    )

    prompt = f"""
DEEP STRUCTURAL ANALYSIS - Repository Code Review

## Repository Files Under Analysis:
{file_summary}

## Your Task: Provide Comprehensive Repository Analysis

Analyze the entire repository structure, codebase patterns, technology choices, and architecture. Return VALID JSON output conforming to the RepoAnalysis schema with the following fields:

### 1. PROJECT_TITLE (string, 3-100 chars)
- Provide a clear, concise project name based on repository content
- Example: "FastAPI E-Commerce Backend", "React Dashboard UI"
- Should reflect the actual purpose and domain

### 2. SUMMARY (string, 50-2000 chars)
- Provide a 2-3 sentence high-level overview including:
  * Project purpose and primary domain/use case
  * Core technology stack (languages, frameworks, key libraries)
  * Key architectural components and their purposes
  * Unique selling points or notable features

### 3. TECH_STACK (array of strings, 1-15 items)
- List ALL significant technologies, frameworks, and tools detected:
  * Programming languages used
  * Web frameworks (FastAPI, Django, React, Vue, etc.)
  * Databases and data stores
  * Caching layers
  * Message queues
  * Cloud platforms or deployment tools
  * Testing frameworks
  * CI/CD tools
  * Authentication/authorization systems
- Examples: ["Python 3.11", "FastAPI", "PostgreSQL", "Redis", "Docker", "GitHub Actions"]

### 4. ARCHITECTURE_DIAGRAM (string - Valid Mermaid.js)
- Generate a CLEAN, VALID Mermaid.js architecture diagram showing:
  * Major components and modules
  * Data flow between components
  * External service integrations
  * Database/storage interactions
  * API endpoints or communication patterns
- Use appropriate Mermaid syntax:
  * graph TD; or flowchart LR for hierarchical/flow diagrams
  * graph LR; or flowchart TB for side-by-side layouts
  * subgraph for logical groupings
  * Arrows for relationships: --> (sync), -.-> (async), etc.
- CRITICAL: Output ONLY the Mermaid code without markdown fences
- Example structure:
  graph TD;
    A[Web Server] -->|HTTP| B[API Gateway]
    B -->|Query| C[Database]
    B -.->|Cache| D[Redis]
    E[External Service] -->|Webhook| B
- Ensure diagram is readable and meaningful, not trivial

### 5. KEY_FEATURES (array of strings, 1-10 items)
- Identify and list the core functionalities and features:
  * Main user-facing features
  * Backend capabilities
  * Integration points
  * Unique differentiators
- Be specific and descriptive
- Examples: ["Real-time user notifications", "Multi-tenant support", "OAuth2 authentication", "GraphQL API"]

### 6. GENERATED_README (string - Full Markdown, 200+ chars)
- Generate a PRODUCTION-READY README.md with complete sections:
  
  # [Project Name]
  [One-line description]
  
  ## Overview
  [Detailed description of what the project does and why it exists]
  
  ## Key Features
  - Feature 1
  - Feature 2
  - Feature 3
  
  ## Technology Stack
  - Backend: [Tech details]
  - Frontend: [Tech details]
  - Database: [Tech details]
  
  ## Architecture
  [Brief architecture explanation]
  
  ## Installation
  [Step-by-step setup instructions]
  - Prerequisites
  - Clone/setup steps
  - Configuration
  - Database setup if applicable
  
  ## Usage
  [Examples of how to use the project]
  - Basic examples
  - API endpoints if applicable
  - Configuration options
  
  ## Project Structure
  [Brief overview of directory layout]
  
  ## Contributing
  [Guidelines for contributions]
  
  ## License
  [License information]
  
- Markdown should be clean, professional, and well-formatted
- Include actual content based on repository analysis, not generic templates
- Make it immediately useful for developers discovering the project

### 7. CODE_SMELLS (array of strings, 3-5 items)
- Identify 3-5 SPECIFIC, ACTIONABLE code quality improvements:
  * File/location where issue exists (if determinable)
  * Specific problem with concrete impact
  * Recommended solution
- Prioritize by impact (most critical first)
- Examples:
  * "Remove 12 unused imports in src/utils.py - reduces module dependencies"
  * "Extract authenticate() method (45 lines) in handlers.py:234 - improves testability"
  * "Replace dynamic imports in config.py with explicit imports - aids type checking"
  * "Add type hints to legacy database query functions - enables IDE support"
  * "Consolidate 8 similar SQL queries into parameterized helpers - reduces duplication"

## CRITICAL REQUIREMENTS:
✓ Return ONLY valid JSON matching the RepoAnalysis schema
✓ All required fields must be present and valid
✓ architecture_diagram must be valid Mermaid.js syntax (no markdown code fences)
✓ generated_readme must be complete, professional Markdown
✓ Avoid generic/template content - use actual repository analysis
✓ Be specific and actionable in all recommendations
✓ Ensure tech_stack reflects actual detected technologies
✓ Make key_features meaningful and project-specific

""".strip()

    return prompt


# ============================================================================
# Repository Analysis Function
# ============================================================================

def _estimate_token_count(text: str) -> int:
    """
    Rough estimation of token count for text (1 token ≈ 4 chars for English).
    
    Args:
        text: Text to estimate tokens for.
        
    Returns:
        Approximate token count.
    """
    return len(text) // 4


def _select_key_files(file_contents: dict[str, str], max_total_chars: int = 50000) -> dict[str, str]:
    """
    Select key files from repository to stay within token limits.
    
    Prioritizes:
    1. Configuration files (requirements.txt, package.json, etc.)
    2. Main entry points (main.py, app.py, index.js, etc.)
    3. README and docs
    4. Core source files
    
    Args:
        file_contents: Full dictionary of file contents.
        max_total_chars: Maximum characters to keep.
        
    Returns:
        Filtered dictionary of key files.
    """
    # Priority order for file patterns
    priority_patterns = [
        ("requirements.txt", "package.json", "pyproject.toml", "Cargo.toml"),  # Deps
        ("README.md", "README.rst", ".md"),  # Documentation
        ("main.py", "app.py", "index.js", "index.ts", "server.js", "src/main.py"),  # Entry points
        (".env.example", "config", "settings", "constants"),  # Config
        ("setup.py", "Makefile", "docker-compose.yml", "Dockerfile"),  # Setup
    ]
    
    selected = {}
    total_chars = 0
    
    # First pass: priority files
    for pattern_group in priority_patterns:
        for path, content in file_contents.items():
            if any(pattern in path for pattern in pattern_group):
                if total_chars + len(content) <= max_total_chars:
                    selected[path] = content
                    total_chars += len(content)
    
    # Second pass: fill remaining space with other files
    for path, content in file_contents.items():
        if path not in selected and total_chars + len(content) <= max_total_chars:
            selected[path] = content
            total_chars += len(content)
    
    return selected if selected else {list(file_contents.keys())[0]: list(file_contents.values())[0]}


def analyze_repository(file_contents: dict[str, str]) -> RepoAnalysis:
    """
    Analyze a repository using Google's Gemini AI model with error handling.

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
        RuntimeError: If API rate limit is exceeded (after retry).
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

    # Check token count and implement fallback for large repositories
    total_content_size = sum(len(content) for content in file_contents.values())
    if total_content_size > 50000:  # Approx 12,500 tokens
        print(f"⚠️  Large repository detected ({total_content_size} chars). Using key files only...")
        file_contents = _select_key_files(file_contents, max_total_chars=50000)

    # Create analysis prompt
    prompt = create_analysis_prompt(file_contents)

    # Call Gemini API with structured output and error handling
    try:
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

    except Exception as e:
        # Handle specific error types
        error_message = str(e)
        
        if "429" in error_message or "rate" in error_message.lower():
            raise RuntimeError(
                "API Rate Limit Exceeded: Too many requests to Gemini API. "
                "Please wait a moment and retry. Consider implementing request throttling."
            ) from e
        
        if "token" in error_message.lower() or "quota" in error_message.lower():
            raise RuntimeError(
                "Token Quota Exceeded: The input or model is consuming too many tokens. "
                "Consider analyzing a smaller repository or fewer files."
            ) from e
        
        if "401" in error_message or "unauthorized" in error_message.lower():
            raise ValueError(
                "Invalid API Key: GEMINI_API_KEY appears to be invalid or expired. "
                "Please verify your credentials in the .env file."
            ) from e
        
        # Re-raise with more context
        raise RuntimeError(
            f"Repository analysis failed: {error_message}. "
            "Ensure GEMINI_API_KEY is valid and the API is accessible."
        ) from e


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

� PROJECT: {analysis.project_title}
──────────────────────────────────────────────────────────────────

📋 SUMMARY
──────────────────────────────────────────────────────────────────
{analysis.summary}

🛠️  TECHNOLOGY STACK
──────────────────────────────────────────────────────────────────
"""
    for tech in analysis.tech_stack:
        output += f"  • {tech}\n"

    output += f"""
✨ KEY FEATURES
──────────────────────────────────────────────────────────────────
"""
    for feature in analysis.key_features:
        output += f"  • {feature}\n"

    output += f"""
🏗️  ARCHITECTURE
──────────────────────────────────────────────────────────────────
{analysis.architecture_diagram}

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

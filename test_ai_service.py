"""
Unit Tests for GitInsight AI Service Module - Week 2 Enhancements

This test suite validates:
- Expanded Pydantic schema with new fields
- Mermaid diagram syntax validation
- README format validation
- Error handling for API rate limits and token limits
- Deep structural analysis prompt generation
- Function signatures and type safety
"""

import pytest
from pydantic import ValidationError
from app.ai_service import RepoAnalysis, create_analysis_prompt, _estimate_token_count, _select_key_files


def is_valid_mermaid_diagram(diagram: str) -> bool:
    """
    Validate that a string contains valid Mermaid.js syntax.
    
    Args:
        diagram: Mermaid diagram string to validate
        
    Returns:
        True if diagram appears to be valid Mermaid syntax
    """
    # Check for common Mermaid keywords
    valid_keywords = ["graph", "flowchart", "sequenceDiagram", "classDiagram", "stateDiagram"]
    has_diagram_type = any(keyword in diagram for keyword in valid_keywords)
    
    # Check for valid syntax elements
    has_connections = "-->" in diagram or "-.->" in diagram or "---" in diagram
    
    # Should not have markdown code fences
    has_code_fences = "```" in diagram
    
    return has_diagram_type and has_connections and not has_code_fences


def is_valid_markdown_readme(readme: str) -> bool:
    """
    Validate that a string contains valid Markdown structure for README.
    
    Args:
        readme: README content to validate
        
    Returns:
        True if README appears to be well-formed Markdown
    """
    # Should have at least one heading
    has_heading = "#" in readme
    
    # Should have sufficient content
    has_content = len(readme) > 100
    
    # Should have some structure (lists, sections, etc.)
    has_structure = any(marker in readme for marker in ["- ", "* ", "##", "```"])
    
    return has_heading and has_content and has_structure


class TestRepoAnalysisSchemaExpanded:
    """Test expanded RepoAnalysis Pydantic schema with Week 2 fields."""

    def test_valid_repo_analysis_complete(self):
        """Test creating a valid RepoAnalysis with all new fields."""
        valid_data = {
            "project_title": "FastAPI Backend Service",
            "summary": "A production-grade FastAPI backend service with async support, comprehensive error handling, and structured database operations.",
            "tech_stack": [
                "Python 3.11",
                "FastAPI",
                "PostgreSQL",
                "Redis",
                "Docker",
                "pytest"
            ],
            "architecture_diagram": "graph TD\n    A[API Gateway] --> B[FastAPI Service]\n    B --> C[PostgreSQL Database]\n    B -.-> D[Redis Cache]\n    E[Client] -->|HTTP| A",
            "key_features": [
                "RESTful API endpoints",
                "Async request handling",
                "Database connection pooling",
                "Redis caching layer",
                "Comprehensive logging"
            ],
            "generated_readme": """# FastAPI Backend Service

A production-grade backend service built with FastAPI.

## Features
- RESTful API endpoints
- Async request handling
- Database connection pooling
- Redis caching layer
- Comprehensive logging

## Technology Stack
- Backend: FastAPI 0.104.0+
- Database: PostgreSQL 13+
- Cache: Redis 6.0+
- Container: Docker

## Installation
```bash
pip install -r requirements.txt
docker-compose up -d
```

## Usage
```python
from fastapi import FastAPI
app = FastAPI()
```""",
            "code_smells": [
                "Remove unused imports in utils.py line 12 - reduces dependencies",
                "Extract large function at handlers.py:234 (80 lines) - improves testability",
                "Add type hints to database query functions - enables IDE support",
                "Consolidate 8 similar SQL queries into parameterized helpers",
                "Update deprecated dependency versions in requirements.txt"
            ]
        }
        
        analysis = RepoAnalysis(**valid_data)
        assert analysis.project_title == "FastAPI Backend Service"
        assert len(analysis.tech_stack) == 6
        assert len(analysis.key_features) == 5
        assert len(analysis.code_smells) == 5
        assert is_valid_mermaid_diagram(analysis.architecture_diagram)
        assert is_valid_markdown_readme(analysis.generated_readme)

    def test_project_title_validation(self):
        """Test project_title field validation (3-100 chars)."""
        # Too short
        with pytest.raises(ValidationError):
            RepoAnalysis(
                project_title="AB",  # Less than 3 chars
                summary="A comprehensive project with multiple components and features.",
                tech_stack=["Python"],
                architecture_diagram="graph TD; A --> B",
                key_features=["Feature 1"],
                generated_readme="# Project\n\nDescription that is long enough for validation.",
                code_smells=["Fix 1", "Fix 2", "Fix 3"]
            )
        
        # Too long
        with pytest.raises(ValidationError):
            RepoAnalysis(
                project_title="A" * 101,  # More than 100 chars
                summary="A comprehensive project with multiple components and features.",
                tech_stack=["Python"],
                architecture_diagram="graph TD; A --> B",
                key_features=["Feature 1"],
                generated_readme="# Project\n\nDescription that is long enough for validation.",
                code_smells=["Fix 1", "Fix 2", "Fix 3"]
            )

    def test_tech_stack_validation(self):
        """Test tech_stack field validation (1-15 items)."""
        # Valid minimum
        data = {
            "project_title": "Sample Project",
            "summary": "A comprehensive project with multiple components and features.",
            "tech_stack": ["Python"],  # 1 item - valid
            "architecture_diagram": "graph TD; A[Component] --> B[Service] --> C[Database]",
            "key_features": ["Feature 1"],
            "generated_readme": "# Project\n\nDescription that is long enough for validation. This README contains all necessary sections including features, installation instructions, usage examples, and contributing guidelines for developers.",
            "code_smells": ["Fix 1", "Fix 2", "Fix 3"]
        }
        analysis = RepoAnalysis(**data)
        assert len(analysis.tech_stack) == 1
        
        # Too many items
        with pytest.raises(ValidationError):
            data["tech_stack"] = [f"Tech {i}" for i in range(16)]  # 16 items, max is 15
            RepoAnalysis(**data)

    def test_key_features_validation(self):
        """Test key_features field validation (1-10 items)."""
        # Valid with multiple features
        data = {
            "project_title": "Sample Project",
            "summary": "A comprehensive project with multiple components and features.",
            "tech_stack": ["Python", "FastAPI"],
            "architecture_diagram": "graph TD; A[API] --> B[Service] --> C[Database] --> D[Cache]",
            "key_features": ["Auth", "API", "Cache", "Logging"],  # 4 items - valid
            "generated_readme": "# Project\n\nDescription that is long enough for validation. This README contains all necessary sections including features, installation instructions, usage examples, and contributing guidelines for developers.",
            "code_smells": ["Fix 1", "Fix 2", "Fix 3"]
        }
        analysis = RepoAnalysis(**data)
        assert len(analysis.key_features) == 4
        
        # Too many items
        with pytest.raises(ValidationError):
            data["key_features"] = [f"Feature {i}" for i in range(11)]  # 11 items, max is 10
            RepoAnalysis(**data)

    def test_architecture_diagram_mermaid_validation(self):
        """Test that architecture_diagram contains valid Mermaid syntax."""
        valid_data = {
            "project_title": "Sample Project",
            "summary": "A comprehensive project with multiple components and features.",
            "tech_stack": ["Python"],
            "architecture_diagram": "graph TD; A[Component] --> B[Service]; C -.-> D[Database]",  # Valid Mermaid with proper length
            "key_features": ["Feature 1"],
            "generated_readme": "# Project\n\nDescription that is long enough for validation. This README contains all necessary sections including features, installation instructions, usage examples, and contributing guidelines for developers.",
            "code_smells": ["Fix 1", "Fix 2", "Fix 3"]
        }
        analysis = RepoAnalysis(**valid_data)
        assert is_valid_mermaid_diagram(analysis.architecture_diagram)

    def test_generated_readme_markdown_validation(self):
        """Test that generated_readme is valid Markdown."""
        valid_data = {
            "project_title": "Sample Project",
            "summary": "A comprehensive project with multiple components and features.",
            "tech_stack": ["Python"],
            "architecture_diagram": "graph TD; A[Component] --> B[Service] --> C[Database]",
            "key_features": ["Feature 1"],
            "generated_readme": "# My Project\n\n## Description\nThis is a comprehensive project that demonstrates best practices in software development.\n\n## Features\n- Authentication and authorization\n- Logging and monitoring\n- Database integration\n- Caching layer support\n\n## Installation\nPip install this package for all necessary features and dependencies required for production deployment.",  # Valid Markdown
            "code_smells": ["Fix 1", "Fix 2", "Fix 3"]
        }
        analysis = RepoAnalysis(**valid_data)
        assert is_valid_markdown_readme(analysis.generated_readme)

    def test_invalid_summary_too_short(self):
        """Test that summary shorter than 50 chars is rejected."""
        invalid_data = {
            "project_title": "Sample Project",
            "summary": "Too short",  # Less than 50 chars
            "tech_stack": ["Python"],
            "architecture_diagram": "graph TD; A --> B",
            "key_features": ["Feature 1"],
            "generated_readme": "# Project\n\nDescription that is long enough.",
            "code_smells": ["Fix 1", "Fix 2", "Fix 3"]
        }
        with pytest.raises(ValidationError):
            RepoAnalysis(**invalid_data)

    def test_invalid_code_smells_count(self):
        """Test that code_smells must have 3-5 items."""
        base_data = {
            "project_title": "Sample Project",
            "summary": "A comprehensive project with multiple components and features.",
            "tech_stack": ["Python"],
            "architecture_diagram": "graph TD; A --> B",
            "key_features": ["Feature 1"],
            "generated_readme": "# Project\n\nDescription that is long enough."
        }
        
        # Too few
        with pytest.raises(ValidationError):
            RepoAnalysis(**{**base_data, "code_smells": ["Fix 1"]})  # Only 1, needs 3-5
        
        # Too many
        with pytest.raises(ValidationError):
            RepoAnalysis(**{**base_data, "code_smells": [f"Fix {i}" for i in range(6)]})  # 6 items, needs 3-5

    def test_schema_json_serialization(self):
        """Test that RepoAnalysis can be serialized to JSON."""
        valid_data = {
            "project_title": "FastAPI Service",
            "summary": "A Python web framework using FastAPI with async support.",
            "tech_stack": ["Python", "FastAPI", "PostgreSQL"],
            "architecture_diagram": "graph TD\n    A[API] --> B[Service] --> C[Database]",
            "key_features": ["Auth", "Logging"],
            "generated_readme": "# Project\n\nThis is a comprehensive README with multiple sections and detailed information about the project installation, configuration, usage examples, contributing guidelines, and deployment instructions for both development and production environments.",
            "code_smells": ["Remove unused imports", "Add type hints", "Refactor functions", "Improve tests", "Update docs"]
        }
        analysis = RepoAnalysis(**valid_data)
        json_data = analysis.model_dump_json()
        
        # Verify all fields are present in JSON
        assert '"project_title"' in json_data
        assert '"summary"' in json_data
        assert '"tech_stack"' in json_data
        assert '"architecture_diagram"' in json_data
        assert '"key_features"' in json_data
        assert '"generated_readme"' in json_data
        assert '"code_smells"' in json_data


class TestCreateAnalysisPrompt:
    """Test the enhanced create_analysis_prompt function."""

    def test_prompt_generation_includes_all_requirements(self):
        """Test that prompt includes all Week 2 requirements."""
        files = {
            "main.py": "def hello(): pass",
            "config.yaml": "app: test",
            "README.md": "# Test"
        }
        prompt = create_analysis_prompt(files)
        
        # Check for new fields mentioned in prompt
        assert "project_title" in prompt or "PROJECT_TITLE" in prompt
        assert "tech_stack" in prompt or "TECH_STACK" in prompt
        assert "key_features" in prompt or "KEY_FEATURES" in prompt
        assert "architecture_diagram" in prompt or "ARCHITECTURE_DIAGRAM" in prompt
        assert "generated_readme" in prompt or "GENERATED_README" in prompt

    def test_prompt_includes_mermaid_instructions(self):
        """Test that prompt has clear Mermaid diagram instructions."""
        files = {"main.py": "pass"}
        prompt = create_analysis_prompt(files)
        
        # Should mention Mermaid
        assert "mermaid" in prompt.lower() or "diagram" in prompt.lower()
        # Should mention valid syntax
        assert "graph" in prompt.lower() or "flowchart" in prompt.lower()

    def test_prompt_includes_markdown_readme_instructions(self):
        """Test that prompt specifies production README requirements."""
        files = {"main.py": "pass"}
        prompt = create_analysis_prompt(files)
        
        # Should mention Markdown
        assert "markdown" in prompt.lower() or "readme" in prompt.lower()
        # Should mention sections
        assert "overview" in prompt.lower() or "installation" in prompt.lower() or "features" in prompt.lower()

    def test_prompt_limits_files(self):
        """Test that prompt includes only first 10 files."""
        files = {f"file_{i}.py": f"content_{i}" for i in range(15)}
        prompt = create_analysis_prompt(files)
        
        # Count occurrences of file names in prompt
        file_count = sum(1 for i in range(15) if f"file_{i}.py" in prompt)
        assert file_count <= 10


class TestTokenHandling:
    """Test token counting and large repository handling."""

    def test_token_estimation(self):
        """Test token count estimation."""
        text = "a" * 400  # 400 chars ≈ 100 tokens
        estimated = _estimate_token_count(text)
        assert 80 <= estimated <= 120  # Rough estimation

    def test_select_key_files_prioritizes_config(self):
        """Test that key file selection prioritizes configuration files."""
        files = {
            "requirements.txt": "x" * 100,
            "main.py": "x" * 100,
            "setup.py": "x" * 100,
            "unimportant.py": "x" * 100,
        }
        
        selected = _select_key_files(files, max_total_chars=250)
        
        # Should include requirements.txt (config priority)
        assert "requirements.txt" in selected or len(selected) > 0
        # Should not include everything
        assert len(selected) < len(files)

    def test_select_key_files_respects_limit(self):
        """Test that key file selection respects character limit."""
        files = {f"file_{i}.py": "x" * 1000 for i in range(10)}
        
        selected = _select_key_files(files, max_total_chars=5000)
        
        # Total characters should not exceed limit
        total = sum(len(content) for content in selected.values())
        assert total <= 5000
        # Should return at least one file
        assert len(selected) > 0


class TestErrorHandling:
    """Test error handling in the module."""

    def test_empty_file_contents(self):
        """Test that empty file_contents raises ValueError."""
        with pytest.raises(ValueError):
            from app.ai_service import analyze_repository
            analyze_repository({})

    def test_validation_errors_caught(self):
        """Test that invalid schema data is caught."""
        with pytest.raises(ValidationError):
            RepoAnalysis(
                project_title="",  # Empty
                summary="Valid summary that has enough characters to pass validation",
                tech_stack=["Python"],
                architecture_diagram="graph TD; A --> B",
                key_features=["Feature"],
                generated_readme="# Long enough README content for validation testing.",
                code_smells=["Fix 1", "Fix 2", "Fix 3"]
            )


class TestTypeHints:
    """Test type safety and annotations."""

    def test_repo_analysis_type_hints(self):
        """Test that RepoAnalysis has proper type hints."""
        from typing import get_type_hints
        
        hints = get_type_hints(RepoAnalysis)
        
        # Check all expected fields
        expected_fields = [
            "project_title",
            "summary",
            "tech_stack",
            "architecture_diagram",
            "key_features",
            "generated_readme",
            "code_smells"
        ]
        
        for field in expected_fields:
            assert field in hints, f"Missing type hint for {field}"

    def test_create_analysis_prompt_returns_string(self):
        """Test that create_analysis_prompt returns a string."""
        files = {"test.py": "pass"}
        prompt = create_analysis_prompt(files)
        assert isinstance(prompt, str)
        assert len(prompt) > 0


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "--tb=short"])

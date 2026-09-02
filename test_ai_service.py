"""
Unit Tests for GitInsight AI Service Module

This test suite validates:
- Pydantic schema validation
- Error handling
- Function signatures
- Type safety
"""

import pytest
from pydantic import ValidationError
from app.ai_service import RepoAnalysis, create_analysis_prompt


class TestRepoAnalysisSchema:
    """Test RepoAnalysis Pydantic schema validation."""

    def test_valid_repo_analysis(self):
        """Test creating a valid RepoAnalysis object."""
        valid_data = {
            "summary": "A Python web framework using FastAPI with async support and type hints.",
            "architecture_mermaid": "graph TD\n    A[API] --> B[Service]\n    B --> C[Database]",
            "code_smells": [
                "Remove unused imports in utils.py",
                "Extract large function into smaller methods",
                "Add type hints to legacy code",
                "Reduce cyclomatic complexity in handlers",
                "Consolidate duplicate SQL queries",
            ],
            "generated_readme": "# MyProject\n\nA sample project.\n\n## Features\n- Feature 1\n- Feature 2",
        }
        analysis = RepoAnalysis(**valid_data)
        assert analysis.summary == valid_data["summary"]
        assert len(analysis.code_smells) == 5

    def test_invalid_summary_too_short(self):
        """Test that summary shorter than 50 chars is rejected."""
        invalid_data = {
            "summary": "Too short",  # Less than 50 chars
            "architecture_mermaid": "graph TD; A --> B",
            "code_smells": ["Fix 1", "Fix 2", "Fix 3"],
            "generated_readme": "# Project\n\nDescription that is long enough.",
        }
        with pytest.raises(ValidationError):
            RepoAnalysis(**invalid_data)

    def test_invalid_code_smells_count(self):
        """Test that code_smells must have 3-5 items."""
        # Too few
        invalid_data = {
            "summary": "A comprehensive project with multiple components and features.",
            "architecture_mermaid": "graph TD; A --> B",
            "code_smells": ["Fix 1"],  # Only 1, needs 3-5
            "generated_readme": "# Project\n\nDescription that is long enough.",
        }
        with pytest.raises(ValidationError):
            RepoAnalysis(**invalid_data)

        # Too many
        invalid_data["code_smells"] = [f"Fix {i}" for i in range(6)]  # 6 items, needs 3-5
        with pytest.raises(ValidationError):
            RepoAnalysis(**invalid_data)

    def test_invalid_readme_too_short(self):
        """Test that generated_readme must be at least 200 chars."""
        invalid_data = {
            "summary": "A comprehensive project with multiple components and features.",
            "architecture_mermaid": "graph TD; A --> B",
            "code_smells": ["Fix 1", "Fix 2", "Fix 3"],
            "generated_readme": "Too short",  # Less than 200 chars
        }
        with pytest.raises(ValidationError):
            RepoAnalysis(**invalid_data)

    def test_schema_json_serialization(self):
        """Test that RepoAnalysis can be serialized to JSON."""
        valid_data = {
            "summary": "A Python web framework using FastAPI with async support.",
            "architecture_mermaid": "graph TD\n    A[API] --> B[Service]",
            "code_smells": ["Remove unused imports", "Add type hints", "Refactor functions", "Improve tests", "Update docs"],
            "generated_readme": "# Project\n\nThis is a comprehensive README with multiple sections and detailed information about the project.",
        }
        analysis = RepoAnalysis(**valid_data)
        json_data = analysis.model_dump_json()
        assert '"summary"' in json_data
        assert '"architecture_mermaid"' in json_data
        assert '"code_smells"' in json_data
        assert '"generated_readme"' in json_data


class TestCreateAnalysisPrompt:
    """Test the create_analysis_prompt function."""

    def test_prompt_generation_single_file(self):
        """Test prompt generation with a single file."""
        files = {"main.py": "def hello():\n    print('Hello')"}
        prompt = create_analysis_prompt(files)
        assert "main.py" in prompt
        assert "hello" in prompt
        assert "Analysis Requirements" in prompt

    def test_prompt_generation_multiple_files(self):
        """Test prompt generation with multiple files."""
        files = {
            "main.py": "def hello(): pass",
            "config.yaml": "app:\n  name: Test\n  version: 1.0",
            "README.md": "# Test Project",
        }
        prompt = create_analysis_prompt(files)
        assert "main.py" in prompt
        assert "config.yaml" in prompt
        assert "README.md" in prompt
        assert "Summary" in prompt
        assert "Architecture" in prompt
        assert "Code Smells" in prompt
        assert "README" in prompt

    def test_prompt_truncates_long_files(self):
        """Test that long file contents are truncated to 500 chars."""
        long_content = "x" * 1000
        files = {"long_file.py": long_content}
        prompt = create_analysis_prompt(files)
        # Check that content is truncated and ellipsis is added
        assert "..." in prompt
        # The prompt should contain at most 500 chars of the file
        assert long_content[:500] in prompt

    def test_prompt_limits_to_10_files(self):
        """Test that only first 10 files are included in prompt."""
        files = {f"file_{i}.py": f"content_{i}" for i in range(15)}
        prompt = create_analysis_prompt(files)
        # Count how many files are in the prompt (should be max 10)
        file_count = sum(1 for i in range(15) if f"file_{i}.py" in prompt)
        assert file_count <= 10


class TestErrorHandling:
    """Test error handling in the module."""

    def test_empty_summary_validation(self):
        """Test that empty summary raises ValidationError."""
        with pytest.raises(ValidationError):
            RepoAnalysis(
                summary="",
                architecture_mermaid="graph TD; A --> B",
                code_smells=["Fix 1", "Fix 2", "Fix 3"],
                generated_readme="# Long enough README content for validation testing.",
            )

    def test_empty_code_smells_list(self):
        """Test that empty code_smells list raises ValidationError."""
        with pytest.raises(ValidationError):
            RepoAnalysis(
                summary="A comprehensive project with multiple components.",
                architecture_mermaid="graph TD; A --> B",
                code_smells=[],  # Empty list
                generated_readme="# Long enough README content for validation testing.",
            )


class TestTypeHints:
    """Test type safety and annotations."""

    def test_repo_analysis_type_hints(self):
        """Test that RepoAnalysis has proper type hints."""
        import inspect
        from typing import get_type_hints

        hints = get_type_hints(RepoAnalysis)
        assert "summary" in hints
        assert "architecture_mermaid" in hints
        assert "code_smells" in hints
        assert "generated_readme" in hints

        # Verify types
        assert hints["summary"] == str
        assert hints["architecture_mermaid"] == str
        assert hints["generated_readme"] == str


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "--tb=short"])

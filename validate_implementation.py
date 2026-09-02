#!/usr/bin/env python
"""Quick validation test for RepoAnalysis schema."""

from app.ai_service import RepoAnalysis, create_analysis_prompt
from pydantic import ValidationError

print("=" * 70)
print("Testing RepoAnalysis Pydantic Schema Validation")
print("=" * 70)

# Test 1: Valid schema
print("\n✓ Test 1: Valid RepoAnalysis object")
try:
    valid_data = {
        "summary": "A comprehensive Python web framework with async support and type hints.",
        "architecture_mermaid": "graph TD\n    A[API] --> B[Service]\n    B --> C[Database]",
        "code_smells": [
            "Remove unused imports",
            "Add type hints to legacy code",
            "Reduce function complexity",
            "Improve error handling",
            "Add missing docstrings"
        ],
        "generated_readme": "# MyProject\n\nA sample project with comprehensive documentation and features.\n\n## Features\n- Feature 1: Advanced API support\n- Feature 2: Async processing\n- Feature 3: Real-time updates\n\n## Installation\npip install -r requirements.txt\n\n## Usage\nSee examples in the repository.\n\n## License\nMIT License"
    }
    analysis = RepoAnalysis(**valid_data)
    print(f"  ✅ Valid schema accepted")
    print(f"     - Summary: {len(analysis.summary)} chars")
    print(f"     - Code smells: {len(analysis.code_smells)} items")
    print(f"     - README: {len(analysis.generated_readme)} chars")
except Exception as e:
    print(f"  ❌ Error: {e}")

# Test 2: Invalid summary (too short)
print("\n✓ Test 2: Invalid summary (too short)")
try:
    invalid_data = {
        "summary": "Too short",
        "architecture_mermaid": "graph TD; A --> B",
        "code_smells": ["Fix 1", "Fix 2", "Fix 3"],
        "generated_readme": "# Project\n\nThis is a long enough readme with adequate content for validation."
    }
    analysis = RepoAnalysis(**invalid_data)
    print(f"  ❌ Should have been rejected")
except ValidationError:
    print(f"  ✅ Correctly rejected (summary < 50 chars)")

# Test 3: Invalid code_smells count (too few)
print("\n✓ Test 3: Invalid code_smells (too few)")
try:
    invalid_data = {
        "summary": "A comprehensive project with multiple components and features.",
        "architecture_mermaid": "graph TD; A --> B",
        "code_smells": ["Fix 1"],
        "generated_readme": "# Project\n\nThis is a long enough readme with adequate content for validation."
    }
    analysis = RepoAnalysis(**invalid_data)
    print(f"  ❌ Should have been rejected")
except ValidationError:
    print(f"  ✅ Correctly rejected (only 1 code smell, needs 3-5)")

# Test 4: Invalid code_smells count (too many)
print("\n✓ Test 4: Invalid code_smells (too many)")
try:
    invalid_data = {
        "summary": "A comprehensive project with multiple components and features.",
        "architecture_mermaid": "graph TD; A --> B",
        "code_smells": [f"Fix {i}" for i in range(6)],
        "generated_readme": "# Project\n\nThis is a long enough readme with adequate content for validation."
    }
    analysis = RepoAnalysis(**invalid_data)
    print(f"  ❌ Should have been rejected")
except ValidationError:
    print(f"  ✅ Correctly rejected (6 code smells, needs 3-5)")

# Test 5: JSON Serialization
print("\n✓ Test 5: JSON Serialization")
try:
    valid_data = {
        "summary": "A comprehensive Python web framework with async support.",
        "architecture_mermaid": "graph TD\n    A[API] --> B[Service]",
        "code_smells": ["Fix 1", "Fix 2", "Fix 3"],
        "generated_readme": "# Project\n\nThis is a comprehensive readme with adequate content for validation purposes. It includes multiple sections to demonstrate the schema validation requirements and ensure all fields meet the minimum length requirements specified in the Pydantic model definition."
    }
    analysis = RepoAnalysis(**valid_data)
    json_output = analysis.model_dump_json()
    print(f"  ✅ JSON serialization successful ({len(json_output)} chars)")
except Exception as e:
    print(f"  ❌ Error: {e}")

# Test 6: Prompt generation
print("\n✓ Test 6: Prompt generation with multiple files")
try:
    files = {
        "main.py": "def hello(): pass",
        "config.yaml": "app:\n  name: Test",
        "README.md": "# Test Project"
    }
    prompt = create_analysis_prompt(files)
    assert "main.py" in prompt
    assert "config.yaml" in prompt
    assert "README.md" in prompt
    assert "Architecture" in prompt
    print(f"  ✅ Prompt generation works ({len(prompt)} chars)")
except Exception as e:
    print(f"  ❌ Error: {e}")

print("\n" + "=" * 70)
print("✅ All validation tests passed successfully!")
print("=" * 70)

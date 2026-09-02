# GitInsight AI Core Module - Week 1 Implementation

## Overview

The AI Core module provides a sophisticated repository analysis service powered by Google's Gemini AI model. It generates comprehensive insights including project summaries, architecture diagrams, code quality assessments, and professional README documentation.

## Module Structure

```
app/
├── __init__.py                 # Package initialization
└── ai_service.py              # Core AI analysis module
example_usage.py               # Example usage demonstration
.env.example                   # Environment template
requirements.txt               # Python dependencies
```

## Key Features

### 1. **RepoAnalysis Pydantic Schema**

Type-safe data model for repository analysis with the following fields:

| Field | Type | Description | Constraints |
|-------|------|-------------|-------------|
| `summary` | `str` | High-level project overview and tech stack | 50-2000 chars |
| `architecture_mermaid` | `str` | Valid Mermaid.js diagram of system architecture | 20+ chars |
| `code_smells` | `list[str]` | Actionable code quality improvements | 3-5 items |
| `generated_readme` | `str` | Comprehensive README.md documentation | 200+ chars |

**Pydantic Best Practices Applied:**
- Field validation with `min_length`/`max_length`
- JSON schema documentation via `description` parameter
- `ConfigDict` for model configuration
- Type hints for IDE support and static analysis

### 2. **Gemini API Integration**

The module uses Google's Gemini API with structured output capability:

```python
response = client.models.generate_content(
    model="gemini-2.5-flash",
    config=genai.types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        response_mime_type="application/json",
        response_schema=RepoAnalysis,
        temperature=0.2,  # Low for reproducibility
    ),
)
```

**Features:**
- **Structured Output**: Ensures JSON response adheres to RepoAnalysis schema
- **System Instructions**: Positions model as Senior Software Architect
- **Low Temperature**: 0.2 for consistent, reproducible results
- **Safe Parsing**: JSON validated against Pydantic schema

### 3. **Core Functions**

#### `analyze_repository(file_contents: dict[str, str]) -> RepoAnalysis`

Main analysis function that:
1. Validates input (non-empty file contents)
2. Loads GEMINI_API_KEY from .env
3. Creates detailed analysis prompt
4. Calls Gemini API with structured output
5. Returns validated RepoAnalysis object

**Error Handling:**
- Raises `ValueError` for empty inputs or missing API key
- Raises `Exception` for API failures
- Graceful error messages with diagnostic information

#### `create_analysis_prompt(file_contents: dict[str, str]) -> str`

Generates a detailed, well-structured prompt that:
- Includes file summaries (first 10 files, 500 chars each)
- Specifies analysis requirements
- Requests Mermaid diagram without markdown wrappers
- Defines code smell criteria (specificity, priority, actionability)
- Outlines comprehensive README structure

#### `format_analysis_output(analysis: RepoAnalysis) -> str`

Formats analysis results into a readable report with:
- Unicode box drawing for visual hierarchy
- Emoji indicators for each section
- Proper markdown formatting
- Clear section separation

### 4. **System Instruction**

```
Senior Software Architect (15+ years experience)
Expertise:
- System architecture and design patterns
- Code quality assessment and best practices
- Technology stack evaluation
- Technical documentation
```

This positions the model to provide professional, architectural-level insights.

## Installation & Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

**Required packages:**
- `pydantic==2.13.5` - Data validation and settings
- `google-genai==2.20.0` - Google Generative AI
- `python-dotenv==1.2.3` - Environment variable management

### 2. Configure API Key

Create `.env` file in project root:

```bash
cp .env.example .env
```

Add your Gemini API key:

```env
GEMINI_API_KEY=your_actual_api_key_here
```

Get your API key from: [Google AI Studio](https://makersuite.google.com/app/apikey)

## Usage

### Basic Usage

```python
from app.ai_service import analyze_repository, format_analysis_output

# Prepare repository files
files = {
    "main.py": "print('Hello')",
    "config.yaml": "version: 1.0",
}

# Analyze repository
analysis = analyze_repository(files)

# Display results
print(format_analysis_output(analysis))
```

### Run Example

```bash
python example_usage.py
```

### Run as Module

```bash
python -m app.ai_service
```

## Implementation Details

### Type Hints & Static Analysis

All functions include:
- Complete type annotations
- Docstring parameter documentation
- Return type declarations
- IDE autocomplete support

### Error Handling Strategy

1. **Input Validation**: Check non-empty file contents
2. **Configuration Validation**: Verify API key presence
3. **API Error Handling**: Catch and re-raise with context
4. **Schema Validation**: Pydantic validates API response

### Security Considerations

- API key loaded from `.env` using `python-dotenv`
- No hardcoded secrets
- Environment variable is read-only
- `.env` excluded from version control (in `.gitignore`)

### Performance Optimization

- **Temperature = 0.2**: Reduces variance, faster inference
- **Model Selection**: `gemini-2.5-flash` for speed/quality balance
- **Structured Output**: Eliminates post-processing parsing

## API Response Schema

The Gemini API returns structured JSON conforming to:

```json
{
  "summary": "High-level project overview...",
  "architecture_mermaid": "graph TD; A[Component] --> B[Service]",
  "code_smells": [
    "Recommendation 1",
    "Recommendation 2",
    "Recommendation 3"
  ],
  "generated_readme": "# Project Title\n\n## Features..."
}
```

This is automatically validated and typed as `RepoAnalysis` by Pydantic.

## Extending the Module

### Custom Analysis Prompt

Modify `create_analysis_prompt()` to:
- Add domain-specific analysis criteria
- Adjust file summaries (change [:500] slice)
- Add custom instructions for specific tech stacks

### Custom System Instructions

Update `SYSTEM_INSTRUCTION` string to:
- Adjust architect persona
- Add domain-specific expertise
- Customize analysis focus areas

### Response Schema Extensions

Extend `RepoAnalysis` with additional fields:

```python
class RepoAnalysis(BaseModel):
    # ... existing fields ...
    security_assessment: str = Field(..., description="Security analysis")
    performance_recommendations: list[str] = Field(...)
```

## Testing & Validation

### Run Syntax Check

```bash
python -m py_compile app/ai_service.py
```

### Type Checking

```bash
mypy app/ai_service.py
```

### Code Quality

```bash
flake8 app/ai_service.py
black --check app/ai_service.py
```

## Troubleshooting

### API Key Not Found
**Error:** `GEMINI_API_KEY not found in environment variables`
**Solution:** 
1. Verify `.env` file exists
2. Check .env contains `GEMINI_API_KEY=<your-key>`
3. Restart terminal/IDE after adding .env

### Empty Input Error
**Error:** `file_contents cannot be empty`
**Solution:** Provide at least one file in the repository dictionary

### Schema Validation Error
**Error:** Response doesn't match RepoAnalysis schema
**Solution:**
1. Check API response is valid JSON
2. Ensure all required fields are present
3. Verify field types match schema

### Connection Error
**Error:** Cannot connect to Gemini API
**Solution:**
1. Check internet connectivity
2. Verify API key is valid
3. Check API quota hasn't been exceeded

## Code Quality Metrics

- **Type Coverage**: 100% - All functions fully typed
- **Documentation**: Comprehensive docstrings for all functions
- **Error Handling**: Graceful error messages with context
- **Pydantic Usage**: Full validation on input/output
- **API Integration**: Follows Google AI best practices

## Week 1 Deliverables Checklist

✅ **RepoAnalysis Pydantic Schema**
- `summary` field with validation
- `architecture_mermaid` field for Mermaid diagrams
- `code_smells` list field (3-5 items)
- `generated_readme` comprehensive documentation field

✅ **Gemini Integration**
- System instruction for Senior Architect role
- Prompt template for repository analysis
- Structured output using `response_schema`
- JSON MIME type configuration
- Temperature set to 0.2

✅ **Repository Analysis Function**
- `analyze_repository()` function implementation
- .env file configuration for API key
- Error handling for empty inputs
- Python-dotenv integration

✅ **Code Quality**
- Full type annotations
- Comprehensive docstrings
- Modular, clean code structure
- Security best practices
- Example usage demonstration

## Next Steps (Week 2+)

1. **Database Integration**: Store analysis results in database
2. **Caching**: Cache analyses for identical repositories
3. **API Endpoint**: Create FastAPI endpoint for analysis
4. **Batch Processing**: Handle multiple repositories
5. **Report Generation**: Export analysis to PDF/HTML
6. **Monitoring**: Add logging and usage metrics

## References

- [Google Generative AI Python SDK](https://ai.google.dev/tutorials/python_quickstart)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Mermaid.js Diagrams](https://mermaid.js.org/)
- [Google AI Studio](https://makersuite.google.com/)

## Support & Contact

For issues or questions, refer to:
- Inline code documentation
- Example usage in `example_usage.py`
- API error messages with troubleshooting steps

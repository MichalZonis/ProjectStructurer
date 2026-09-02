# GitInsight AI Core - Quick Reference Guide

## 🚀 Quick Start (2 minutes)

### 1. Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Configure API key
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 2. Test
```bash
# Validate everything works
python validate_implementation.py
```

### 3. Use
```python
from app.ai_service import analyze_repository

files = {"main.py": "print('hello')"}
result = analyze_repository(files)
print(result.summary)
```

---

## 📚 Key Components

### RepoAnalysis Schema
```python
@dataclass
summary: str              # 50-2000 chars: Project + tech stack
architecture_mermaid: str # Mermaid diagram (no markdown fences)
code_smells: list[str]    # 3-5 improvements
generated_readme: str     # 200+ chars: Professional README
```

### Main Function
```python
def analyze_repository(file_contents: dict[str, str]) -> RepoAnalysis:
    """Analyze repository using Gemini AI with structured output."""
    # Returns typed RepoAnalysis object
```

### Utility
```python
def format_analysis_output(analysis: RepoAnalysis) -> str:
    """Format results into readable report."""
```

---

## 🔧 Configuration

### Environment Variables
```env
# Required
GEMINI_API_KEY=sk-...  # Get from https://makersuite.google.com/app/apikey
```

### API Settings
- **Model**: `gemini-2.5-flash`
- **Temperature**: 0.2 (reproducible)
- **Response Type**: JSON with schema validation

---

## 📝 Examples

### Basic Analysis
```python
from app.ai_service import analyze_repository, format_analysis_output

files = {
    "main.py": open("main.py").read(),
    "config.py": open("config.py").read(),
}

analysis = analyze_repository(files)
print(format_analysis_output(analysis))
```

### Access Fields
```python
print(analysis.summary)              # str
print(analysis.architecture_mermaid) # str (Mermaid diagram)
print(analysis.code_smells)          # list[str]
print(analysis.generated_readme)     # str
```

### JSON Export
```python
json_str = analysis.model_dump_json()
# Save to file
with open("analysis.json", "w") as f:
    f.write(json_str)
```

---

## ✅ Validation Constraints

| Field | Min | Max | Type |
|-------|-----|-----|------|
| summary | 50 | 2000 | str |
| architecture_mermaid | 20 | - | str |
| code_smells | 3 | 5 | list |
| generated_readme | 200 | - | str |

---

## 🐛 Troubleshooting

### API Key Error
```
GEMINI_API_KEY not found in environment variables
```
**Solution**: Add to `.env`: `GEMINI_API_KEY=your_key`

### Empty Input Error
```
file_contents cannot be empty. Provide at least one file.
```
**Solution**: Pass at least one file: `{"main.py": "content"}`

### Schema Validation Error
```
validation error for RepoAnalysis
```
**Solutions**:
- Check summary >= 50 chars
- Check code_smells has 3-5 items
- Check generated_readme >= 200 chars

### Connection Error
```
Failed to connect to Gemini API
```
**Solutions**:
- Check internet connection
- Verify API key is valid
- Check API quota hasn't been exceeded

---

## 📂 File Structure

```
app/
  ai_service.py       # Core module (use this)
  __init__.py         # Exports for convenience

example_usage.py      # Usage examples
validate_implementation.py  # Validation tests
test_ai_service.py    # Unit tests

AI_CORE_DOCUMENTATION.md    # Full documentation
IMPLEMENTATION_SUMMARY.md   # This summary
.env.example          # Template
```

---

## 🔗 Useful Commands

```bash
# Validate implementation
python validate_implementation.py

# Run example
python example_usage.py

# Run as module
python -m app.ai_service

# Check syntax
python -m py_compile app/ai_service.py

# Type check
mypy app/ai_service.py

# Format code
black app/ai_service.py

# Lint
flake8 app/ai_service.py
```

---

## 💡 Tips & Tricks

### Optimize for Speed
```python
# Use smaller files for faster processing
files = {path: content for path, content in files.items() 
         if path.endswith(('.py', '.md', '.yaml'))}
```

### Custom Prompts
Modify `create_analysis_prompt()` in `app/ai_service.py` to:
- Add domain-specific criteria
- Adjust file summary length
- Change analysis focus areas

### Extend Schema
Add fields to `RepoAnalysis` class:
```python
class RepoAnalysis(BaseModel):
    # ... existing fields ...
    security_assessment: str = Field(...)
```

---

## 📊 Performance Notes

- **Temperature 0.2**: Low for consistency, fast generation
- **Model**: `gemini-2.5-flash` optimized for speed/quality
- **Typical latency**: 3-5 seconds for small repos
- **Max files included**: First 10 files

---

## 🔐 Security Notes

- ✅ API keys stored in .env (not hardcoded)
- ✅ .env excluded from git (.gitignore)
- ✅ No credentials in logs
- ✅ HTTPS for API calls
- ✅ Input validation before API call

---

## 📞 Support

- **Docs**: See `AI_CORE_DOCUMENTATION.md`
- **Examples**: Check `example_usage.py`
- **Tests**: Run `validate_implementation.py`
- **Issues**: Check error message with diagnostic info

---

## 🎯 Next Steps

1. ✅ Set GEMINI_API_KEY in .env
2. ✅ Run validation: `python validate_implementation.py`
3. ✅ Try example: `python example_usage.py`
4. ✅ Review docs: `AI_CORE_DOCUMENTATION.md`
5. 📋 Build API endpoint (Week 2)
6. 💾 Add database storage (Week 2)

---

**Version**: 0.1.0
**Status**: Production Ready ✅
**Last Updated**: August 31, 2026

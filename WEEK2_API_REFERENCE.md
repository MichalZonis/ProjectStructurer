# Week 2 API Quick Reference Guide

## 🎯 Updated Schema Fields

The `RepoAnalysis` response now includes 7 fields:

```json
{
  "project_title": "string (3-100 chars)",
  "summary": "string (50-2000 chars)",
  "tech_stack": ["string array (1-15 items)"],
  "architecture_diagram": "string (Mermaid.js syntax, no code fences)",
  "key_features": ["string array (1-10 items)"],
  "generated_readme": "string (200+ chars, valid Markdown)",
  "code_smells": ["string array (3-5 items)"]
}
```

---

## 📡 API Endpoints

### 1. POST `/api/analyze` - Main Analysis Endpoint

**Request:**
```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "files": {
      "main.py": "def main():\n    print(\"Hello\")",
      "requirements.txt": "fastapi==0.104.0",
      "README.md": "# Project"
    }
  }'
```

**Successful Response (200 OK):**
```json
{
  "project_title": "FastAPI Application",
  "summary": "A Python web application using FastAPI framework...",
  "tech_stack": ["Python", "FastAPI", "YAML"],
  "architecture_diagram": "graph TD\n  A[API] --> B[Service]\n  B --> C[Database]",
  "key_features": ["REST API", "Request validation"],
  "generated_readme": "# FastAPI Application\n\n## Overview...",
  "code_smells": ["Remove unused imports", "Add type hints", "Improve error handling", "Update dependencies", "Add tests"]
}
```

**Error Responses:**

| Status | Condition | Message |
|--------|-----------|---------|
| 400 | No files provided | "No files provided. Include at least one file..." |
| 400 | Invalid API key | "Invalid API Key: GEMINI_API_KEY appears to be invalid..." |
| 413 | Repository too large | "Request too large. Please provide fewer or smaller files." |
| 429 | Rate limit | "API rate limit exceeded. Please retry after a moment." |
| 500 | Unexpected error | "Analysis failed: {error details}" |

---

### 2. GET `/` - Health Check

**Request:**
```bash
curl http://localhost:8000/
```

**Response:**
```json
{
  "message": "GitInsight AI Analysis API is running",
  "version": "2.0.0",
  "docs_url": "/docs",
  "endpoints": {
    "analyze": "POST /api/analyze",
    "health": "GET /"
  }
}
```

---

### 3. GET `/api/health` - Detailed Status

**Request:**
```bash
curl http://localhost:8000/api/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "GitInsight AI Analysis",
  "version": "2.0.0",
  "features": [
    "Repository analysis",
    "Architecture diagramming",
    "README generation",
    "Code quality assessment",
    "Tech stack detection"
  ]
}
```

---

## 📋 Request Payload Structure

### Minimal Valid Request:
```json
{
  "files": {
    "main.py": "print('hello')"
  }
}
```

### Comprehensive Example:
```json
{
  "files": {
    "src/main.py": "def main():\n    return 'Hello'",
    "src/config.py": "DEBUG = True\nDB_URL = 'postgresql://...'",
    "requirements.txt": "fastapi==0.104.0\nuvicorn==0.24.0\nsqlalchemy==2.0.0",
    "README.md": "# My Project\n\nDescription here",
    "setup.py": "from setuptools import setup\nsetup(name='myproject')",
    "Dockerfile": "FROM python:3.11\nWORKDIR /app",
    ".env.example": "DATABASE_URL=postgresql://user:pass@host/db",
    "docker-compose.yml": "version: '3.8'\nservices: ...",
    "pyproject.toml": "[tool.poetry]\nname = 'myproject'",
    "tests/test_main.py": "def test_main(): ..."
  }
}
```

### Constraints:
- **Minimum files:** 1
- **File paths:** Any string (e.g., "main.py", "src/utils/helpers.py")
- **File content:** Any text (code, config, documentation)
- **Max files recommended:** 10-15 (optimization for token limits)
- **Max total size:** ~50KB (auto-truncates larger repos)

---

## 🎨 Mermaid Diagram Format

The `architecture_diagram` field contains valid Mermaid.js syntax without markdown code fences.

### Valid Examples:

**Example 1: Component Architecture**
```
graph TD
  A[Web Client] -->|HTTP| B[FastAPI Server]
  B -->|Query| C[(PostgreSQL)]
  B -.->|Cache| D[Redis]
  E[External API] -->|Webhook| B
```

**Example 2: Flowchart**
```
flowchart LR
  A[Input] --> B{Process}
  B -->|Valid| C[Output]
  B -->|Invalid| D[Error]
  D --> A
```

**Example 3: System Diagram**
```
graph TB
  subgraph Client Layer
    A[Web UI]
    B[Mobile App]
  end
  subgraph Server Layer
    C[API Gateway]
    D[Business Logic]
  end
  subgraph Data Layer
    E[Database]
    F[Cache]
  end
  A --> C
  B --> C
  C --> D
  D --> E
  D -.-> F
```

### Rules:
- ✅ No markdown code fences (```)
- ✅ Valid Mermaid syntax (graph, flowchart, subgraph)
- ✅ Clear component labels
- ✅ Meaningful connections
- ❌ No plain text descriptions
- ❌ No HTML/CSS

---

## 📖 README Format

The `generated_readme` field contains valid Markdown for a complete project README.

### Structure:
```markdown
# Project Title

One-line description of the project.

## Overview
Multi-paragraph description of what the project does and why.

## Key Features
- Feature 1 description
- Feature 2 description
- Feature 3 description

## Technology Stack
- **Language:** Python 3.11
- **Framework:** FastAPI
- **Database:** PostgreSQL
- **Cache:** Redis
- **Container:** Docker

## Installation

### Prerequisites
- Python 3.11+
- PostgreSQL 13+
- Docker (optional)

### Steps
1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Configure environment: `cp .env.example .env`
4. Start the application: `python main.py`

## Usage

### API Endpoints
- `POST /api/analyze` - Analyze a repository
- `GET /` - Health check
- `GET /api/health` - Detailed status

### Example
```python
from app.ai_service import analyze_repository
result = analyze_repository({"main.py": "print('hello')"})
```

## Project Structure
```
project/
├── app/
│   ├── main.py
│   └── ai_service.py
├── tests/
│   └── test_ai_service.py
├── requirements.txt
├── README.md
└── .env.example
```

## Contributing
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a pull request

## License
MIT License - See LICENSE file for details
```

### Requirements:
- ✅ Minimum 200 characters
- ✅ At least one heading (#)
- ✅ Clear section structure
- ✅ Valid Markdown formatting
- ✅ Practical, specific content
- ❌ No template placeholders if avoidable
- ❌ No empty sections

---

## 🔍 Tech Stack Field Examples

```json
"tech_stack": [
  "Python 3.11",
  "FastAPI",
  "PostgreSQL",
  "Redis",
  "Docker",
  "pytest",
  "GitHub Actions",
  "OAuth2",
  "SQLAlchemy",
  "Pydantic"
]
```

### Include:
- Programming languages with versions
- Web frameworks and libraries
- Databases and caching systems
- Deployment/container technologies
- Testing frameworks
- CI/CD tools
- Authentication/authorization systems
- Notable dependencies

### Avoid:
- Generic terms (e.g., "code", "backend")
- Internal project names
- Duplicate entries
- Version-specific patch versions

---

## 🐛 Code Smells Format

Each item should be specific, actionable, and impact-focused:

```json
"code_smells": [
  "Remove 12 unused imports in src/utils.py - reduces dependencies and import time",
  "Extract authenticate() method (45 lines) in handlers.py:234 - improves testability and reusability",
  "Add type hints to database query functions - enables IDE autocomplete and catches type errors early",
  "Consolidate 8 similar SQL queries into parameterized helpers - reduces duplication and SQL injection risk",
  "Update deprecated dependencies in requirements.txt - security patches and performance improvements"
]
```

### Each Smell Should Include:
1. **Specific location** (file, line number if possible)
2. **Concrete problem** (what's wrong)
3. **Impact statement** (why it matters)
4. **Recommended action** (what to do)

---

## ⚡ Performance Considerations

### Token Limits:
- **Auto-truncation threshold:** 50,000 characters (~12,500 tokens)
- **File selection strategy:** Configuration → Main → Docs → Source
- **Max files analyzed:** 10 (when auto-selected)

### Optimization Tips:
1. Include only relevant files
2. Remove large binary files
3. Exclude generated/cache files
4. Prioritize source code over docs
5. Use smaller repository chunks for huge projects

### File Priority Order (for large repos):
1. `requirements.txt`, `package.json`, `pyproject.toml`
2. `README.md`, documentation files
3. `main.py`, `app.py`, `server.js`, entry points
4. Configuration files
5. Setup files (`setup.py`, `Dockerfile`, etc.)

---

## 🔒 Security Notes

- **API Key:** Store GEMINI_API_KEY in `.env` file, never commit to version control
- **Sensitive Files:** Don't include files with secrets (API keys, passwords, etc.)
- **File Content:** Analyze only public repository content
- **Rate Limiting:** Implement per-client limits in production
- **HTTPS:** Use HTTPS in production deployments

---

## 🧪 Testing the API

### Using Python Requests:
```python
import requests

url = "http://localhost:8000/api/analyze"
payload = {
    "files": {
        "main.py": "def hello(): pass",
        "config.yaml": "app: test"
    }
}

response = requests.post(url, json=payload)
result = response.json()
print(f"Project: {result['project_title']}")
print(f"Tech Stack: {', '.join(result['tech_stack'])}")
```

### Using FastAPI Test Client:
```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

response = client.post(
    "/api/analyze",
    json={
        "files": {
            "main.py": "print('test')"
        }
    }
)

assert response.status_code == 200
data = response.json()
assert "project_title" in data
```

---

## 📞 Support & Troubleshooting

### Issue: "Invalid API Key"
**Solution:** Ensure GEMINI_API_KEY is set in `.env` and valid

### Issue: "Request too large"
**Solution:** Provide fewer or smaller files

### Issue: "Rate limit exceeded"
**Solution:** Wait before retrying, consider implementing request throttling

### Issue: Missing fields in response
**Solution:** Check that all required fields are present in the API response

### Issue: Invalid Mermaid diagram
**Solution:** Validate diagram syntax doesn't include markdown code fences

---

## 📚 Documentation Links

- **Mermaid Docs:** https://mermaid.js.org/
- **FastAPI Docs:** https://fastapi.tiangolo.com/
- **Pydantic Docs:** https://docs.pydantic.dev/
- **Google Gemini API:** https://ai.google.dev/

---

**Last Updated:** Week 2 Implementation
**API Version:** 2.0.0

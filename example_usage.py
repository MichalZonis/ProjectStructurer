"""
Example: Using the GitInsight AI Service

This script demonstrates how to use the RepoAnalysis module to analyze
a repository using Google's Gemini API.

Prerequisites:
    1. Set GEMINI_API_KEY in .env file
    2. Install dependencies: pip install -r requirements.txt
"""

from app.ai_service import analyze_repository, format_analysis_output


def main():
    """
    Example: Analyze a sample repository structure.
    """
    # Sample repository files to analyze
    sample_repository = {
        "main.py": """
from fastapi import FastAPI
from app.ai_service import analyze_repository

app = FastAPI(title="GitInsight API", version="0.1.0")

@app.post("/analyze")
async def analyze_repo(files: dict[str, str]):
    return analyze_repository(files)
        """,
        "requirements.txt": """
fastapi==0.141.1
pydantic==2.13.5
google-genai==2.20.0
python-dotenv==1.2.3
uvicorn==0.52.4
        """,
        "README.md": """
# GitInsight

An AI-powered repository analysis tool.

## Features
- Automated code analysis
- Architecture visualization
- Code quality assessment

## Installation
pip install -r requirements.txt
        """,
        "config.py": """
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    API_KEY = os.getenv("GEMINI_API_KEY")
    MODEL = "gemini-2.5-flash"
    TEMPERATURE = 0.2
        """,
    }

    print("🚀 Starting Repository Analysis...")
    print(f"📁 Analyzing {len(sample_repository)} files\n")

    try:
        # Perform analysis
        analysis = analyze_repository(sample_repository)

        # Display results
        output = format_analysis_output(analysis)
        print(output)

        # Save results to file
        with open("analysis_report.txt", "w", encoding="utf-8") as f:
            f.write(output)
        print("\n✅ Report saved to: analysis_report.txt")

    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        print("\nPlease ensure:")
        print("  1. .env file exists in the project root")
        print("  2. GEMINI_API_KEY is set in the .env file")
        print("  3. You have valid Google Generative AI API access")
    except Exception as e:
        print(f"❌ Analysis Error: {e}")
        print("\nDebugging Information:")
        print(f"  Error Type: {type(e).__name__}")
        print(f"  Error Message: {str(e)}")


if __name__ == "__main__":
    main()

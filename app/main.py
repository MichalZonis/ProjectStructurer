from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Dict
from app.ai_service import analyze_repository, RepoAnalysis, format_analysis_output

app = FastAPI(
    title="GitInsight AI Analysis API",
    description="Deep structural analysis of GitHub repositories using AI",
    version="2.0.0"
)


class RepoRequest(BaseModel):
    """Request model for repository analysis."""
    files: Dict[str, str] = Field(
        ...,
        description="Dictionary mapping file paths to their contents. Example: {'main.py': 'print(hello)', 'README.md': '# Project'}",
        min_items=1,
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "files": {
                    "src/main.py": "def main():\n    print('Hello')\n\nif __name__ == '__main__':\n    main()",
                    "README.md": "# My Project\n\nThis is a sample project.",
                    "requirements.txt": "fastapi==0.104.0\nuvicorn==0.24.0"
                }
            }
        }


class AnalysisResponse(BaseModel):
    """Response model for successful analysis."""
    success: bool = True
    data: RepoAnalysis


class ErrorResponse(BaseModel):
    """Response model for errors."""
    success: bool = False
    error: str
    error_type: str = "analysis_error"


@app.get("/")
def read_root():
    """Health check endpoint."""
    return {
        "message": "GitInsight AI Analysis API is running",
        "version": "2.0.0",
        "docs_url": "/docs",
        "endpoints": {
            "analyze": "POST /api/analyze",
            "health": "GET /"
        }
    }


@app.post("/api/analyze", response_model=RepoAnalysis)
async def analyze_repo(payload: RepoRequest):
    """
    Analyze a repository and return structured analysis.
    
    Args:
        payload: RepoRequest containing file paths and contents
        
    Returns:
        RepoAnalysis: Structured analysis with project details, architecture, 
                     tech stack, features, README, and code quality insights
                     
    Raises:
        HTTPException: 400 for validation errors, 429 for rate limits, 
                      500 for internal errors
    """
    try:
        # Validate input
        if not payload.files:
            raise HTTPException(
                status_code=400,
                detail="No files provided. Include at least one file in the 'files' dictionary."
            )
        
        # Call analysis service
        analysis = analyze_repository(payload.files)
        return analysis
        
    except ValueError as e:
        # Handle validation and configuration errors
        raise HTTPException(status_code=400, detail=str(e))
        
    except RuntimeError as e:
        # Handle API errors
        error_str = str(e)
        if "Rate Limit" in error_str:
            raise HTTPException(
                status_code=429,
                detail="API rate limit exceeded. Please retry after a moment."
            )
        elif "Token Quota" in error_str:
            raise HTTPException(
                status_code=413,
                detail="Request too large. Please provide fewer or smaller files."
            )
        else:
            raise HTTPException(status_code=500, detail=error_str)
            
    except Exception as e:
        # Handle unexpected errors
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


@app.get("/api/health")
async def health_check():
    """Detailed health check endpoint."""
    return {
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
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from groq import Groq
import re
import os

app = FastAPI(title="Vijay AI Code Agent")

# Enable CORS for frontend interaction
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
#GROQ_API_KEY = "your groq api key here"
#MODEL_NAME = "llama-3.3-70b-versatile"

#client = Groq(api_key=GROQ_API_KEY)

class CodeReviewRequest(BaseModel):
    code: str
    language: str
    focus_areas: list[str] = []

class CodeRewriteRequest(BaseModel):
    code: str
    language: str

@app.post("/api/review")
async def review_code(request: CodeReviewRequest):
    if not request.code.strip():
        raise HTTPException(status_code=400, detail="Code cannot be empty")
    
    focus_str = ", ".join(request.focus_areas) if request.focus_areas else "General Quality Audit"
    
    prompt = f"""
    You are the 'Vijay AI Code Agent', a world-class senior software auditor and security expert. 
    Perform a DEEP AUDIT on the following {request.language} code.
    Focus Areas: {focus_str}.
    
    Structure your response with these exact Markdown headers:
    ### Critical
    (Immediate security threats, data loss risks, or total system failures)
    ### High
    (Major leaks, significant logical bugs, or extreme performance bottlenecks)
    ### Medium
    (Anti-patterns, maintenance debt, or missing documentation)
    ### Low
    (Syntactic sugar suggestions, naming conventions, or minor lint updates)
    
    Maintain an authoritative, precise, and professional tone.
    
    CODE TO AUDIT:
    ```{request.language}
    {request.code}
    ```
    """
    
    try:
        completion = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=2000,
            top_p=0.9
        )
        
        review_text = completion.choices[0].message.content
        return {"raw_review": review_text}
    except Exception as e:
        print(f"AUDIT ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/rewrite")
async def rewrite_code(request: CodeRewriteRequest):
    if not request.code.strip():
        raise HTTPException(status_code=400, detail="Code cannot be empty")
    
    prompt = f"""
    You are the 'Vijay AI Code Agent' synthesis engine. Your goal is to rewrite code to be Mathematically Perfect and highly optimized.
    Follow all best practices for {request.language}.
    
    Requirements:
    1. Zero-Security Vulnerabilities.
    2. O(n) or better performance optimization.
    3. Production-Ready, clean, and self-documenting code.
    
    Output format:
    A brief synthesis summary followed by ONLY ONE markdown code block.
    
    CODE:
    ```{request.language}
    {request.code}
    ```
    """
    
    try:
        completion = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=3000,
            top_p=0.9
        )
        
        rewritten_content = completion.choices[0].message.content
        return {"rewritten_code": rewritten_content}
    except Exception as e:
        print(f"SYNTHESIS ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Serve frontend files
frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

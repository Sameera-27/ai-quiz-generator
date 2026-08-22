"""
Backend server launcher for AI Quiz Generator API.
Starts Uvicorn ASGI server hosting FastAPI backend on http://localhost:8000.
"""

import uvicorn

if __name__ == "__main__":
    print("=" * 70)
    print("AI QUIZ GENERATOR — FASTAPI BACKEND SERVER")
    print("Hosting API on: http://localhost:8000")
    print("Interactive Swagger Docs: http://localhost:8000/docs")
    print("=" * 70)
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=False)

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from services.parser_service import extract_text_from_pdf
from services.rag_service import index_resume, query_resume
from services.llm_service import analyze_resume_with_llm
from models.schemas import ResumeAnalysisResponse
import uuid

app = FastAPI(
    title="AI Resume Analyzer API",
    description="Upload a resume and a job description to get ATS scoring, skill gap analysis, and improvement suggestions.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For production, you should restrict this to your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Welcome to the AI Resume Analyzer API. Go to /docs for the Swagger UI."}

@app.post("/analyze/", response_model=ResumeAnalysisResponse)
async def analyze_resume(
    file: UploadFile = File(..., description="The candidate's resume in PDF format"),
    job_description: str = Form(..., description="The target Job Description")
):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported currently.")
    
    # 1. Read and parse PDF
    try:
        pdf_bytes = await file.read()
        resume_text = extract_text_from_pdf(pdf_bytes)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing PDF: {str(e)}")
        
    if not resume_text.strip():
        raise HTTPException(status_code=400, detail="Could not extract any text from the PDF. It might be an image-based PDF.")

    # 2. Index in Vector DB (RAG step)
    resume_id = str(uuid.uuid4())
    try:
        index_resume(resume_id, resume_text)
    except Exception as e:
        print(f"Warning: Failed to index resume in ChromaDB: {e}")
    
    # 3. Retrieve relevant info based on JD (Simulating RAG retrieval)
    retrieved_context = query_resume(resume_id, job_description, n_results=5)
    
    # Combine full text and highlights
    combined_text = f"--- FULL RESUME ---\n{resume_text}\n\n"
    if retrieved_context:
        combined_text += f"--- HIGHLIGHTED RELEVANT SECTIONS (RAG) ---\n{retrieved_context}"
    
    # 4. Analyze with LLM
    try:
        analysis = analyze_resume_with_llm(combined_text, job_description)
        return analysis
    except ValueError as e:
        # E.g. Missing API Key
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing with LLM: {str(e)}")

# Add __main__ block to make it runnable via python main.py
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

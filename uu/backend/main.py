import os
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional

# Import local modules
from backend.extract_pdf import extract_text_from_pdf, segment_paragraphs
from backend.stylometry import get_paragraph_features
from backend.clustering import cluster_paragraphs, detect_style_shifts
from backend.citation_analysis import analyze_citations
from backend.semantic_search import find_source_matches

app = FastAPI(title="Document Integrity Analysis System")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

class AnalysisResult(BaseModel):
    stitched_score: float
    estimated_authors: int
    paragraphs: List[dict]
    suspicious: List[dict]
    sources: List[dict]

@app.post("/upload", response_model=AnalysisResult)
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # 1. Extraction
        text = extract_text_from_pdf(file_path)
        paragraphs = segment_paragraphs(text)
        
        if not paragraphs:
            raise HTTPException(status_code=400, detail="Could not extract paragraphs from PDF.")
        
        # 2. Stylometry & Clustering
        features = get_paragraph_features(paragraphs)
        labels, author_count = cluster_paragraphs(features)
        
        # 3. Authorship Labels
        for i, p in enumerate(paragraphs):
            p['author'] = chr(65 + labels[i])
        
        # 4. Forensics
        style_shifts = detect_style_shifts(labels)
        citation_issues = analyze_citations(paragraphs)
        
        all_suspicious = style_shifts + citation_issues
        # Remove duplicates by ID if needed, merge reasons
        unique_suspicious = {}
        for item in all_suspicious:
            pid = item['id']
            if pid in unique_suspicious:
                unique_suspicious[pid]['reason'] += " + " + item['reason']
            else:
                unique_suspicious[pid] = item
        
        suspicious_list = list(unique_suspicious.values())
        
        # 5. Semantic Search for flagged ones
        flagged_data = [p for p in paragraphs if p['id'] in unique_suspicious]
        sources = find_source_matches(flagged_data)
        
        # 6. Stitch Score Calculation
        # Components: 
        # - Transitions frequency (ratio of shifts to total paragraphs)
        # - Author count (penalty for > 1)
        # - Citation issues
        # - High similarity matches
        
        transition_rate = len(style_shifts) / len(paragraphs) if paragraphs else 0
        author_penalty = min((author_count - 1) * 20, 40) if author_count > 1 else 0
        citation_penalty = min(len(citation_issues) * 10, 20)
        
        # Base score
        stitched_score = (transition_rate * 50) + author_penalty + citation_penalty
        
        # Add boost for high similarity matches
        max_similarity = 0
        for s in sources:
            for m in s['matches']:
                max_similarity = max(max_similarity, m['similarity'])
        
        if max_similarity > 80:
            stitched_score += 30
        
        stitched_score = min(max(stitched_score, 0), 100)
        
        # Prepare output
        output_paragraphs = [{"id": p['id'], "author": p['author'], "text": p['text']} for p in paragraphs]
        
        return {
            "stitched_score": round(stitched_score, 1),
            "estimated_authors": author_count,
            "paragraphs": output_paragraphs,
            "suspicious": suspicious_list,
            "sources": sources
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
    finally:
        # Cleanup if needed
        pass

# Serve frontend static files
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

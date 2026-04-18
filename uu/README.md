# Document Integrity Analysis System

A forensic tool for detecting "stitched authorship" in academic papers.

## Features
- **PDF Stylometry**: Analyzes 8+ linguistic features per paragraph.
- **Authorship Clustering**: Automatically identifies distinct writing styles using KMeans & Silhouette Score.
- **Style Shift Detection**: Flags abrupt transitions between authorship clusters.
- **Citation Forensics**: Detects temporal and thematic anomalies in references.
- **Semantic Tracing**: Cross-references flagged segments with ArXiv to find potential original sources.

## Setup & Running
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the server:
   ```bash
   python3 -m backend.main
   ```
3. Open `http://localhost:8000` in your browser.

## Tech Stack
- **Backend**: FastAPI, NLTK, Scikit-learn, Sentence-Transformers.
- **Frontend**: Vanilla JS, Chart.js, HTML/CSS (Glassmorphism design).

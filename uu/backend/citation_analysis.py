import re
from collections import Counter

def extract_citations(text):
    """Extracts years and bracketed citations from text."""
    # Matches patterns like [1], [1, 2], [1-5] or (Author, 2020)
    brackets = re.findall(r'\[[\d,\s-]+\]', text)
    years = re.findall(r'\b(19|20)\d{2}\b', text)
    return brackets, [int(y) for y in years]

def analyze_citations(paragraphs):
    """Analyzes citation distribution and temporal consistency."""
    results = []
    global_years = []
    
    for p in paragraphs:
        brackets, years = extract_citations(p['text'])
        global_years.extend(years)
        p['citations'] = {
            "count": len(brackets),
            "years": years
        }
        
    # Check for temporal inconsistency
    if not global_years:
        return []
        
    avg_year = sum(global_years) / len(global_years)
    
    suspicious = []
    for p in paragraphs:
        if p['citations']['years']:
            p_avg = sum(p['citations']['years']) / len(p['citations']['years'])
            if abs(p_avg - avg_year) > 10: # 10 year drift
                suspicious.append({
                    "id": p['id'],
                    "reason": f"Citation temporal drift: Avg year {int(p_avg)} vs paper avg {int(avg_year)}"
                })
        
        # Topic drift (heuristic: if a paragraph has many citations but very different year clusters)
        # For simplicity, we'll just flag extreme outliers
    
    return suspicious

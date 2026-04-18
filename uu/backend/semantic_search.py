from sentence_transformers import SentenceTransformer, util
import requests
import xml.etree.ElementTree as ET

# Load a lightweight model
try:
    model = SentenceTransformer('all-MiniLM-L6-v2')
except Exception:
    model = None

def get_embeddings(text_list):
    """Generates embeddings for a list of texts."""
    if not model:
        return None
    return model.encode(text_list, convert_to_tensor=True)

def search_arxiv(query, max_results=3):
    """Searches ArXiv for a given query string."""
    base_url = 'http://export.arxiv.org/api/query?'
    # Clean query for URL
    clean_query = re.sub(r'[^\w\s]', '', query[:200])
    params = f"search_query=all:{clean_query}&start=0&max_results={max_results}"
    
    try:
        response = requests.get(base_url + params, timeout=5)
        if response.status_code != 200:
            return []
        
        # Parse Atom feed
        root = ET.fromstring(response.content)
        matches = []
        for entry in root.findall('{http://www.w3.org/2005/Atom}entry'):
            title = entry.find('{http://www.w3.org/2005/Atom}title').text
            summary = entry.find('{http://www.w3.org/2005/Atom}summary').text
            matches.append({
                "title": title.strip(),
                "source": "arXiv",
                "similarity": 0, # To be computed
                "snippet": summary[:200].strip() + "..."
            })
        return matches
    except Exception as e:
        print(f"ArXiv Search Error: {e}")
        return []

import re

def find_source_matches(flagged_paragraphs):
    """Traces possible original sources for flagged paragraphs."""
    results = []
    for p in flagged_paragraphs:
        # For the sake of the demo, if we can't hit real APIs or want it fast:
        # In a real system, we'd do a more robust embedding search.
        matches = search_arxiv(p['text'])
        
        # Compute similarity if model is available
        if model and matches:
            p_emb = model.encode(p['text'], convert_to_tensor=True)
            for m in matches:
                m_emb = model.encode(m['title'], convert_to_tensor=True)
                score = util.cos_sim(p_emb, m_emb).item()
                m['similarity'] = round(score * 100, 1)
            
            # Sort by similarity
            matches = sorted(matches, key=lambda x: x['similarity'], reverse=True)

        results.append({
            "paragraph_id": p['id'],
            "matches": matches[:2]
        })
    return results

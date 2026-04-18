from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
import numpy as np

def cluster_paragraphs(features):
    """Clusters paragraphs based on stylometric features."""
    if len(features) < 2:
        return [0] * len(features), 1
    
    # Scale features
    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(features)
    
    # Determine optimal K (from 2 up to min(len/2, 5))
    max_k = min(len(features), 6)
    best_k = 1
    best_score = -1
    
    if max_k < 2:
        return [0] * len(features), 1

    # Silhouette Score requires at least 2 clusters
    for k in range(2, max_k):
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = kmeans.fit_predict(scaled_features)
        score = silhouette_score(scaled_features, labels)
        if score > best_score:
            best_score = score
            best_k = k
            
    # If no clear multi-author signal (low silhouette or k=1 is better in reality)
    # We'll use k=1 if best_score is very low, but the requirement says "stable clusters"
    # For now, let's re-run with best_k
    if best_k == 1:
        return [0] * len(features), 1
        
    kmeans = KMeans(n_clusters=best_k, random_state=42, n_init=10)
    final_labels = kmeans.fit_predict(scaled_features)
    
    return final_labels.tolist(), int(best_k)

def detect_style_shifts(labels):
    """Identifies indices where the cluster label changes from the previous paragraph."""
    shifts = []
    for i in range(1, len(labels)):
        if labels[i] != labels[i-1]:
            shifts.append({
                "id": i + 1,
                "reason": f"Style shift detected: Author {chr(65+labels[i-1])} → {chr(65+labels[i])}"
            })
    return shifts

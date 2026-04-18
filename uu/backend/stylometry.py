import nltk
import re
import numpy as np
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords
from textstat import flesch_reading_ease

# Ensure NLTK data is available
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
    nltk.data.find('taggers/averaged_perceptron_tagger')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')
    nltk.download('averaged_perceptron_tagger')
    nltk.download('punkt_tab')

FUNCTION_WORDS = set(['the', 'and', 'a', 'to', 'of', 'in', 'i', 'is', 'that', 'it', 'on', 'you', 'for', 'with', 'was', 'as', 'are', 'with', 'at', 'be', 'this', 'have', 'from', 'or', 'one', 'had', 'by', 'word', 'but', 'not', 'what', 'all', 'were', 'we', 'when', 'your', 'can', 'said', 'there', 'use', 'an', 'each', 'which', 'she', 'do', 'how', 'their', 'if', 'will', 'up', 'other', 'about', 'out', 'many', 'then', 'them', 'these', 'so', 'some', 'her', 'would', 'make', 'like', 'him', 'into', 'time', 'has', 'look', 'two', 'more', 'write', 'go', 'see', 'number', 'no', 'way', 'could', 'my', 'than', 'first', 'water', 'been', 'call', 'who', 'oil', 'its', 'now', 'find'])

def extract_features(text):
    """Computes stylometric features for a given text segment."""
    sentences = sent_tokenize(text)
    words = word_tokenize(text.lower())
    words_no_punct = [w for w in words if w.isalnum()]
    
    if not words_no_punct:
        return [0] * 7 # Fallback
    
    # 1. Avg Sentence Length
    avg_sent_len = len(words) / len(sentences) if sentences else 0
    
    # 2. Vocabulary Richness (Type-Token Ratio)
    ttr = len(set(words_no_punct)) / len(words_no_punct) if words_no_punct else 0
    
    # 3. Function Word Frequency
    func_word_count = sum(1 for w in words if w in FUNCTION_WORDS)
    func_word_freq = func_word_count / len(words) if words else 0
    
    # 4. POS Tag Distribution (Simplified: Nouns, Verbs, Adjectives)
    pos_tags = nltk.pos_tag(words)
    noun_freq = sum(1 for w, t in pos_tags if t.startswith('NN')) / len(words)
    verb_freq = sum(1 for w, t in pos_tags if t.startswith('VB')) / len(words)
    adj_freq = sum(1 for w, t in pos_tags if t.startswith('JJ')) / len(words)
    
    # 5. Punctuation Pattern (Ratio of commas/semicolons to words)
    punct_count = len(re.findall(r'[,;:]', text))
    punct_ratio = punct_count / len(words) if words else 0
    
    # 6. Readability (Flesch)
    readability = flesch_reading_ease(text)
    
    return [
        avg_sent_len,
        ttr,
        func_word_freq,
        noun_freq,
        verb_freq,
        adj_freq,
        punct_ratio,
        readability
    ]

def get_paragraph_features(paragraphs):
    """Batch process paragraphs to get feature vectors."""
    vectors = []
    for p in paragraphs:
        vectors.append(extract_features(p['text']))
    return np.array(vectors)

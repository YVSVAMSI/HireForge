import pdfplumber
import docx
import re
import json
import os
from typing import List, Dict, Tuple
# Avoid heavy imports at module import time to prevent startup crashes
# from sentence_transformers import SentenceTransformer
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity



def extract_text_from_file(path: str) -> str:
    if path.lower().endswith(".pdf"):
        return extract_text_from_pdf(path)
    if path.lower().endswith(".docx") or path.lower().endswith(".doc"):
        return extract_text_from_docx(path)
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def extract_text_from_pdf(path: str) -> str:
    text = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            ptext = page.extract_text() or ""
            text.append(ptext)
    return "\n".join(text)

def extract_text_from_docx(path: str) -> str:
    doc = docx.Document(path)
    texts = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                texts.append(row_text)
    return "\n".join(texts)

# Enhanced skill extractor with advanced NLP techniques
class AdvancedSkillExtractor:
    def __init__(self):
        # Load canonical skills
        base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        models_path = os.path.join(base, "models", "canonical_skills.json")
        if not os.path.exists(models_path):
            models_path = os.path.join(os.path.dirname(base), "models", "canonical_skills.json")
        
        with open(models_path, "r", encoding="utf-8") as f:
            self.canonical_skills = json.load(f)
        
        # Load soft skills
        self.soft_skills = [
            "leadership", "teamwork", "communication", "problem solving", "critical thinking",
            "time management", "adaptability", "creativity", "analytical thinking", "project management",
            "mentoring", "collaboration", "presentation", "negotiation", "decision making",
            "strategic thinking", "innovation", "attention to detail", "multitasking", "initiative"
        ]
        
        # Initialize sentence transformer for semantic matching
        # Lazy import to avoid backend failing to boot if transformers stack mismatches
        try:
            from sentence_transformers import SentenceTransformer
            _ = SentenceTransformer  # silence linter
            self.sentence_model = SentenceTransformer("all-MiniLM-L6-v2")
        except Exception:
            self.sentence_model = None
        
        # Precompute embeddings for canonical skills
        if self.sentence_model:
            self.canonical_embeddings = self.sentence_model.encode(self.canonical_skills)
            self.soft_skills_embeddings = self.sentence_model.encode(self.soft_skills)
    
    def extract_technical_skills(self, text: str) -> List[Dict]:
        """Extract technical skills using multiple methods"""
        found_skills = []
        text_lower = text.lower()
        
        # Method 1: Direct keyword matching
        for skill in self.canonical_skills:
            if re.search(r"\b" + re.escape(skill.lower()) + r"\b", text_lower):
                found_skills.append({
                    "text": skill,
                    "category": "TECHNICAL",
                    "confidence": 0.9,
                    "method": "direct_match"
                })
        
        # Method 2: Versioned technologies (e.g., "Python 3.8", "React 18")
        versioned_patterns = [
            r"\b(python|java|c\+\+|javascript|react|angular|vue|node\.?js|typescript|swift|kotlin|go|rust|php|ruby|scala|r|matlab)\s*\d+(?:\.\d+)*\b",
            r"\b(aws|azure|gcp|docker|kubernetes|jenkins|gitlab|github)\s*\d*(?:\.\d+)*\b",
            r"\b(tensorflow|pytorch|keras|scikit-learn|pandas|numpy|matplotlib|seaborn)\s*\d*(?:\.\d+)*\b"
        ]
        
        for pattern in versioned_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                found_skills.append({
                    "text": match.title(),
                    "category": "TECHNICAL",
                    "confidence": 0.8,
                    "method": "versioned_match"
                })
        
        # Method 3: Semantic similarity for near-matches
        sentences = re.split(r'[.!?]+', text)
        if self.sentence_model:
            for sentence in sentences:
                if len(sentence.strip()) > 10:  # Skip very short sentences
                    sentence_embedding = self.sentence_model.encode([sentence])
                    similarities = cosine_similarity(sentence_embedding, self.canonical_embeddings)[0]
                    
                    for i, similarity in enumerate(similarities):
                        if similarity > 0.7:  # High similarity threshold
                            found_skills.append({
                                "text": self.canonical_skills[i],
                                "category": "TECHNICAL",
                                "confidence": float(similarity),
                                "method": "semantic_match"
                            })
        
        return found_skills
    
    def extract_soft_skills(self, text: str) -> List[Dict]:
        """Extract soft skills using semantic analysis"""
        found_skills = []
        text_lower = text.lower()
        
        # Direct matching for common soft skills
        for skill in self.soft_skills:
            if re.search(r"\b" + re.escape(skill.lower()) + r"\b", text_lower):
                found_skills.append({
                    "text": skill.title(),
                    "category": "SOFT",
                    "confidence": 0.9,
                    "method": "direct_match"
                })
        
        # Semantic matching for soft skills
        sentences = re.split(r'[.!?]+', text)
        if self.sentence_model:
            for sentence in sentences:
                if len(sentence.strip()) > 10:
                    sentence_embedding = self.sentence_model.encode([sentence])
                    similarities = cosine_similarity(sentence_embedding, self.soft_skills_embeddings)[0]
                    
                    for i, similarity in enumerate(similarities):
                        if similarity > 0.6:  # Lower threshold for soft skills
                            found_skills.append({
                                "text": self.soft_skills[i].title(),
                                "category": "SOFT",
                                "confidence": float(similarity),
                                "method": "semantic_match"
                            })
        
        return found_skills
    
    def extract_projects(self, text: str) -> List[Dict]:
        """Extract project information"""
        projects = []
        
        # Look for project patterns
        project_patterns = [
            r"(?:project|developed|built|created|designed|implemented)[^.!?]*(?:using|with|in)\s+([^.!?]+)",
            r"(?:github|gitlab|portfolio)[^.!?]*",
            r"(?:repository|repo)[^.!?]*"
        ]
        
        for pattern in project_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                projects.append({
                    "text": match.strip(),
                    "category": "PROJECT",
                    "confidence": 0.7,
                    "method": "pattern_match"
                })
        
        return projects

# Global extractor instance
_extractor = None

def get_extractor():
    global _extractor
    if _extractor is None:
        _extractor = AdvancedSkillExtractor()
    return _extractor

def extract_skills_from_text(text: str) -> List[Dict]:
    """Enhanced skill extraction with multiple NLP techniques"""
    extractor = get_extractor()
    
    # Extract different types of skills
    technical_skills = extractor.extract_technical_skills(text)
    soft_skills = extractor.extract_soft_skills(text)
    projects = extractor.extract_projects(text)
    
    # Combine all findings
    all_skills = technical_skills + soft_skills + projects
    
    # Deduplicate based on text content
    unique_skills = {}
    for skill in all_skills:
        key = skill['text'].lower().strip()
        if key not in unique_skills or skill['confidence'] > unique_skills[key]['confidence']:
            unique_skills[key] = skill
    
    return list(unique_skills.values())
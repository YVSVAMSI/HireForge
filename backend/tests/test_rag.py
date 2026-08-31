import pytest
from app.services.rag.vector_store import VectorStore
from app.services.rag.assistant import _suggest_followups

def test_suggest_followups():
    # Test followups for ATS query
    ats_followups = _suggest_followups("How to improve ATS score?", "Your ATS score is low.")
    assert "How can I improve my ATS score?" in ats_followups

    # Test followups for skills query
    skills_followups = _suggest_followups("What skills am I missing?", "You are missing React.")
    assert "Suggest a learning roadmap" in skills_followups

    # Test followups for interview query
    interview_followups = _suggest_followups("Prepare me for interview", "Practice coding.")
    assert "Generate technical questions for my role" in interview_followups

def test_vector_store_keyword_search():
    store = VectorStore()
    
    # Add dummy document directly to state for testing keyword search logic
    store.documents = [
        {"id": "doc1", "content": "Python is a high-level programming language", "type": "skills", "user_id": "test_user"},
        {"id": "doc2", "content": "React is a JavaScript library for building user interfaces", "type": "skills", "user_id": "test_user"}
    ]
    
    # Run keyword search query
    results = store._keyword_search("Python programming", k=2, user_id="test_user")
    assert len(results) > 0
    assert "Python" in results[0]["content"]

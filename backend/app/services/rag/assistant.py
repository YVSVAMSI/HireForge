from typing import List, Dict, Optional
from datetime import datetime

from app.services.rag.vector_store import get_vector_store, index_platform_resources
from app.services.gemini_client import generate_text
from app.services.database import get_database


_conversations: Dict[str, List[Dict]] = {}


async def get_conversation(user_id: str) -> List[Dict]:
    db = await get_database()
    doc = await db.database.conversations.find_one({"user_id": user_id})
    if doc:
        return doc.get("messages", [])
    return _conversations.get(user_id, [])


async def save_message(user_id: str, role: str, content: str, sources: List = None):
    db = await get_database()
    message = {
        "role": role,
        "content": content,
        "sources": sources or [],
        "timestamp": datetime.utcnow().isoformat(),
    }
    await db.database.conversations.update_one(
        {"user_id": user_id},
        {"$push": {"messages": message}, "$setOnInsert": {"user_id": user_id}},
        upsert=True,
    )
    if user_id not in _conversations:
        _conversations[user_id] = []
    _conversations[user_id].append(message)


async def chat(user_id: str, message: str, student_context: Optional[Dict] = None) -> Dict:
    store = get_vector_store()
    if not store.documents:
        index_platform_resources()

    retrieved = store.search(message, k=4, user_id=user_id)
    context_parts = [f"[{d['type']}] {d['content'][:1500]}" for d in retrieved]
    if student_context:
        context_parts.insert(0, f"Student Profile: {student_context}")

    context = "\n\n---\n\n".join(context_parts)
    history = await get_conversation(user_id)
    history_text = "\n".join(f"{m['role']}: {m['content'][:300]}" for m in history[-6:])

    system = """You are an AI Career Assistant for a placement preparation platform.
Answer questions about resumes, ATS scores, job matching, interview prep, and learning roadmaps.
Use the retrieved context below. Be specific, actionable, and encouraging.
If information is missing, say so honestly."""

    prompt = f"{system}\n\nContext:\n{context}\n\nRecent conversation:\n{history_text}\n\nStudent question: {message}"
    response = generate_text(prompt)

    sources = [{"type": d["type"], "snippet": d["content"][:200], "relevance": d.get("relevance", 0)} for d in retrieved]
    await save_message(user_id, "user", message)
    await save_message(user_id, "assistant", response, sources)

    suggestions = _suggest_followups(message, response)
    return {"response": response, "sources": sources, "suggestions": suggestions}


def _suggest_followups(question: str, answer: str) -> List[str]:
    q = question.lower()
    if "ats" in q:
        return ["How can I improve my ATS score?", "Rewrite my experience section", "What sections am I missing?"]
    if "skill" in q or "missing" in q:
        return ["Suggest a learning roadmap", "Which projects should I build?", "Recommend certifications"]
    if "interview" in q:
        return ["Generate technical questions for my role", "Practice behavioral questions", "Evaluate my answer"]
    return ["Show my career readiness score", "Match me with available jobs", "Create a 3-month roadmap"]

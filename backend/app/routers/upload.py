from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from app.services.extractor import extract_text_from_file, extract_skills_from_text
from app.services.mapper import map_skills_bulk
from app.services.ats import compute_ats_score
from app.services.recommender import recommend_resources_for_student
from app.utils.storage import save_uploaded_file
import uuid, os

router = APIRouter()

STORAGE_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "uploads")
os.makedirs(STORAGE_DIR, exist_ok=True)

# In-memory store for demo purposes (replace with DB)
STUDENTS_DB = {}  # student_id -> profile dict

@router.post("/upload_resume")
async def upload_resume(file: UploadFile = File(...), name: str = "Student"):
    if file.content_type not in ("application/pdf", "application/msword", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"):
        raise HTTPException(status_code=400, detail="Unsupported file type. Upload PDF/DOCX/DOC.")

    filepath = save_uploaded_file(file, STORAGE_DIR)
    text = extract_text_from_file(filepath)
    # run NER-based extractor
    extracted = extract_skills_from_text(text)
    # canonical mapping
    canonical = map_skills_bulk([e['text'] for e in extracted])
    ats = compute_ats_score(text, canonical)

    student_id = str(uuid.uuid4())
    
    # Get student skills for recommendations
    student_skills = [c['skill'] for c in canonical]
    
    # Generate personalized recommendations (using a sample target skill set)
    sample_target_skills = ["Python", "Machine Learning", "AWS", "SQL", "React", "Docker"]
    recommendations = recommend_resources_for_student(student_skills, sample_target_skills)
    
    profile = {
        "id": student_id,
        "name": name,
        "raw_text": text,
        "extracted": extracted,
        "canonical": canonical,
        "ats": ats,
        "recommendations": recommendations
    }
    STUDENTS_DB[student_id] = profile
    return JSONResponse(content=profile)

@router.get("/student/{student_id}")
async def get_student(student_id: str):
    profile = STUDENTS_DB.get(student_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Student not found")
    return profile

@router.get("/students")
async def list_students():
    return list(STUDENTS_DB.values())
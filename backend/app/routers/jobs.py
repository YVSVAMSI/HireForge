from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import JobProfile, Company, SkillGapAnalysis
from app.services.database import get_database
from app.routers.auth import get_current_user
from typing import List, Dict, Any
import uuid
from datetime import datetime
from bson import ObjectId

router = APIRouter()

@router.get("/students")
async def get_students():
    """List students who explicitly shared profile with admin (shared_with_admin=True)"""
    db = await get_database()
    students = []
    async for s in db.database.students.find({"shared_with_admin": True}):
        latest_resume = (s.get("resumes") or [])[-1] if s.get("resumes") else None
        students.append({
            "id": str(s.get("_id")),
            "name": s.get("name"),
            "email": s.get("email"),
            "branch": s.get("branch", "Not specified"),
            "section": s.get("section", "Not specified"),
            "skills": [c.get("skill") for c in (latest_resume.get("canonical") if latest_resume else [])],
            "ats_score": (latest_resume.get("ats", {}).get("score") if latest_resume else None)
        })
    return students

@router.get("/companies", response_model=List[Company])
async def get_companies():
    """Get all companies"""
    db = await get_database()
    companies = []
    async for company in db.database.companies.find():
        companies.append(Company(
            id=str(company["_id"]),
            name=company["name"],
            industry=company.get("industry", ""),
            size=company.get("size", ""),
            location=company.get("location", ""),
            description=company.get("description", "")
        ))
    return companies

@router.get("/jobs", response_model=List[JobProfile])
async def get_job_profiles():
    """Get all job profiles"""
    db = await get_database()
    jobs = []
    async for job in db.database.job_profiles.find():
        jobs.append(JobProfile(
            id=str(job["_id"]),
            title=job["title"],
            company=job["company"],
            required_skills=job["required_skills"],
            preferred_skills=job.get("preferred_skills", []),
            experience_level=job.get("experience_level", ""),
            salary_range=job.get("salary_range", ""),
            location=job.get("location", ""),
            description=job.get("description", "")
        ))
    return jobs

@router.post("/jobs/{job_id}/analyze_all")
async def analyze_all_students_for_job(job_id: str, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Analyze all students who shared their profile against a specific job"""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admins can analyze all students")
    
    db = await get_database()
    
    try:
        # Get job profile
        job = await db.database.job_profiles.find_one({"_id": ObjectId(job_id)})
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Get all students who shared their profile
        students = []
        async for student in db.database.students.find({"shared_with_admin": True}):
            students.append(student)
        
        if not students:
            return {"message": "No students have shared their profiles yet"}
        
        analyses_created = []
        
        for student in students:
            # Skip if student has no resume analysis
            if not student.get("resumes"):
                continue
            
            latest_resume = student["resumes"][-1]
            student_skills = [skill["skill"] for skill in latest_resume.get("canonical", [])]
            
            # Calculate match
            required_skills = set(job["required_skills"])
            preferred_skills = set(job.get("preferred_skills", []))
            student_skills_set = set(student_skills)
            
            matched_skills = list(required_skills.intersection(student_skills_set))
            missing_skills = list(required_skills - student_skills_set)
            preferred_matched = list(preferred_skills.intersection(student_skills_set))
            
            # Calculate match score
            match_score = (len(matched_skills) / len(required_skills)) * 100 if required_skills else 0
            
            # Generate recommendations
            recommendations = []
            if missing_skills:
                recommendations.append(f"Focus on developing: {', '.join(missing_skills[:3])}")
            if preferred_matched:
                recommendations.append(f"Great! You have preferred skills: {', '.join(preferred_matched)}")
            if match_score < 50:
                recommendations.append("Consider taking relevant courses or certifications")
            elif match_score >= 80:
                recommendations.append("Excellent match! You're well-qualified for this role")
            
            # Priority skills (missing required skills)
            priority_skills = missing_skills[:5]
            
            analysis = {
                "student_id": str(student["_id"]),
                "job_id": job_id,
                "match_score": round(match_score, 2),
                "matched_skills": matched_skills,
                "missing_skills": missing_skills,
                "recommendations": recommendations,
                "priority_skills": priority_skills,
                "job_title": job["title"],
                "company": job["company"],
                "student_name": student["name"],
                "student_branch": student.get("branch", "Not specified"),
                "student_section": student.get("section", "Not specified")
            }
            
            # Check if analysis already exists
            existing = await db.database.analytics.find_one({
                "type": "skill_gap_analysis",
                "student_id": str(student["_id"]),
                "job_id": job_id
            })
            
            if existing:
                # Update existing analysis
                await db.database.analytics.update_one(
                    {"_id": existing["_id"]},
                    {"$set": {"analysis": analysis}}
                )
            else:
                # Create new analysis
                await db.database.analytics.insert_one({
                    "type": "skill_gap_analysis",
                    "student_id": str(student["_id"]),
                    "job_id": job_id,
                    "analysis": analysis,
                    "created_at": datetime.utcnow(),
                    "recommendationSent": False
                })
            
            analyses_created.append(analysis)
        
        return {
            "message": f"Analyzed {len(analyses_created)} students against job",
            "analyses": analyses_created
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/jobs/{job_id}/analyses")
async def get_job_analyses(job_id: str, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Get all analyses for a specific job"""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admins can view job analyses")
    
    db = await get_database()
    
    try:
        analyses = []
        async for analysis_doc in db.database.analytics.find({
            "type": "skill_gap_analysis",
            "job_id": job_id
        }):
            analysis = analysis_doc["analysis"]
            analysis["recommendationSent"] = analysis_doc.get("recommendationSent", False)
            analyses.append(analysis)
        
        return analyses
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/jobs/{job_id}/analyses/{student_id}/send_missing")
async def send_missing_skills_to_student(job_id: str, student_id: str, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Send missing skills notification to a specific student"""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admins can send missing skills")
    
    db = await get_database()
    
    try:
        # Find the analysis
        analysis_doc = await db.database.analytics.find_one({
            "type": "skill_gap_analysis",
            "student_id": student_id,
            "job_id": job_id
        })
        
        if not analysis_doc:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        # Update recommendationSent flag
        await db.database.analytics.update_one(
            {"_id": analysis_doc["_id"]},
            {"$set": {"recommendationSent": True}}
        )
        
        # Add notification to student
        analysis = analysis_doc["analysis"]
        notification = {
            "type": "missing_skills",
            "job_title": analysis["job_title"],
            "company": analysis["company"],
            "missing_skills": analysis["missing_skills"],
            "match_score": analysis["match_score"],
            "matched_skills": analysis["matched_skills"],
            "sent_at": datetime.utcnow()
        }
        
        await db.database.students.update_one(
            {"_id": ObjectId(student_id)},
            {"$push": {"notifications": notification}}
        )
        
        return {"message": "Missing skills sent to student successfully"}
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/students/me/notifications")
async def get_student_notifications(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Get notifications for the current student"""
    # Removed strict role check - rely on authenticated email instead
    email = current_user.get("sub") or current_user.get("email")
    if not email:
        raise HTTPException(status_code=400, detail="Missing user email")
    
    db = await get_database()
    
    try:
        student = await db.database.students.find_one({"email": email})
        if not student:
            return []
        
        notifications = student.get("notifications", [])
        return notifications
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/students/me")
async def delete_my_student_data(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Allow authenticated users to delete their own student data (cascading)."""
    db = await get_database()
    email = current_user.get("sub") or current_user.get("email")
    if not email:
        raise HTTPException(status_code=400, detail="Missing user email")
    
    try:
        # Find student by email
        student = await db.database.students.find_one({"email": email})
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        student_id = str(student["_id"])
        
        # Cascading deletion: Remove all associated data
        # 1. Delete all analytics records for this student
        await db.database.analytics.delete_many({
            "type": "skill_gap_analysis",
            "student_id": student_id
        })
        
        # 2. Delete user record if exists
        if student.get("user_id"):
            await db.database.users.delete_one({"_id": ObjectId(student["user_id"])})
        
        # 3. Delete the student record itself
        await db.database.students.delete_one({"_id": ObjectId(student_id)})
        
        return {
            "message": f"Successfully deleted all data for student: {student.get('name', 'Unknown')}",
            "deleted_student_id": student_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/students/{student_id}")
async def delete_student_data(student_id: str, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Completely delete all data associated with a student (cascading deletion)"""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admins can delete student data")
    
    db = await get_database()
    
    try:
        # Validate ObjectId format
        try:
            object_id = ObjectId(student_id)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid student ID format: {str(e)}")
        
        # Verify student exists
        student = await db.database.students.find_one({"_id": object_id})
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # Cascading deletion: Remove all associated data
        # 1. Delete all analytics records for this student
        analytics_result = await db.database.analytics.delete_many({
            "type": "skill_gap_analysis",
            "student_id": student_id
        })
        
        # 2. Delete user record if exists
        user_deleted = False
        if student.get("user_id"):
            try:
                user_result = await db.database.users.delete_one({"_id": ObjectId(student["user_id"])})
                user_deleted = user_result.deleted_count > 0
            except Exception as e:
                print(f"Warning: Could not delete user record: {str(e)}")
        
        # 3. Delete the student record itself
        student_result = await db.database.students.delete_one({"_id": object_id})
        
        if student_result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Student record not found for deletion")
        
        return {
            "message": f"Successfully deleted all data for student: {student.get('name', 'Unknown')}",
            "deleted_student_id": student_id,
            "analytics_deleted": analytics_result.deleted_count,
            "user_deleted": user_deleted,
            "student_deleted": student_result.deleted_count
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Delete student error: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Failed to delete student: {str(e)}")

@router.post("/jobs/{job_id}/analyze_me")
async def analyze_current_student_for_job(job_id: str, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Analyze the current student's skills against a specific job and store/update the analysis."""
    db = await get_database()
    email = current_user.get("sub") or current_user.get("email")
    if not email:
        raise HTTPException(status_code=400, detail="Missing user email")
    
    try:
        # Get job profile
        job = await db.database.job_profiles.find_one({"_id": ObjectId(job_id)})
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Get student by email
        student = await db.database.students.find_one({"email": email})
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # Ensure there is a resume analysis
        if not student.get("resumes"):
            raise HTTPException(status_code=400, detail="No resume analysis found for this student")
        
        latest_resume = student["resumes"][-1]
        student_skills = [skill["skill"] for skill in latest_resume.get("canonical", [])]
        
        required_skills = set(job.get("required_skills", []))
        preferred_skills = set(job.get("preferred_skills", []))
        student_skills_set = set(student_skills)
        
        matched_skills = list(required_skills.intersection(student_skills_set))
        missing_skills = list(required_skills - student_skills_set)
        preferred_matched = list(preferred_skills.intersection(student_skills_set))
        
        match_score = (len(matched_skills) / len(required_skills)) * 100 if required_skills else 0
        
        recommendations = []
        if missing_skills:
            recommendations.append(f"Focus on developing: {', '.join(missing_skills[:3])}")
        if preferred_matched:
            recommendations.append(f"Great! You have preferred skills: {', '.join(preferred_matched)}")
        if match_score < 50:
            recommendations.append("Consider taking relevant courses or certifications")
        elif match_score >= 80:
            recommendations.append("Excellent match! You're well-qualified for this role")
        
        priority_skills = missing_skills[:5]
        
        analysis = {
            "student_id": str(student["_id"]),
            "job_id": job_id,
            "match_score": round(match_score, 2),
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "recommendations": recommendations,
            "priority_skills": priority_skills,
            "job_title": job.get("title", ""),
            "company": job.get("company", ""),
            "student_name": student.get("name", ""),
            "student_branch": student.get("branch", "Not specified"),
            "student_section": student.get("section", "Not specified")
        }
        
        # Upsert analysis document
        existing = await db.database.analytics.find_one({
            "type": "skill_gap_analysis",
            "student_id": str(student["_id"]),
            "job_id": job_id
        })
        if existing:
            await db.database.analytics.update_one(
                {"_id": existing["_id"]},
                {"$set": {"analysis": analysis, "updated_at": datetime.utcnow()}}
            )
        else:
            await db.database.analytics.insert_one({
                "type": "skill_gap_analysis",
                "student_id": str(student["_id"]),
                "job_id": job_id,
                "analysis": analysis,
                "created_at": datetime.utcnow(),
                "recommendationSent": False
            })
        
        return analysis
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/jobs/{job_id}/analyses/send_missing_batch")
async def send_missing_skills_batch(job_id: str, request_data: Dict[str, Any], current_user: Dict[str, Any] = Depends(get_current_user)):
    """Send missing skills to all students in a specific branch/section group"""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admins can send missing skills")
    
    branch = request_data.get("branch")
    section = request_data.get("section")
    
    if not branch or not section:
        raise HTTPException(status_code=400, detail="Branch and section are required")
    
    db = await get_database()
    
    try:
        # Find all analyses for this job where student belongs to specified branch/section
        analyses = []
        async for analysis_doc in db.database.analytics.find({
            "type": "skill_gap_analysis",
            "job_id": job_id,
            "analysis.student_branch": branch,
            "analysis.student_section": section,
            "recommendationSent": False
        }):
            analyses.append(analysis_doc)
        
        updated_count = 0
        
        for analysis_doc in analyses:
            student_id = analysis_doc["student_id"]
            analysis = analysis_doc["analysis"]
            
            # Update recommendationSent flag
            await db.database.analytics.update_one(
                {"_id": analysis_doc["_id"]},
                {"$set": {"recommendationSent": True}}
            )
            
            # Add notification to student
            notification = {
                "type": "missing_skills",
                "job_title": analysis["job_title"],
                "company": analysis["company"],
                "missing_skills": analysis["missing_skills"],
                "match_score": analysis["match_score"],
                "matched_skills": analysis["matched_skills"],
                "sent_at": datetime.utcnow()
            }
            
            await db.database.students.update_one(
                {"_id": ObjectId(student_id)},
                {"$push": {"notifications": notification}}
            )
            
            updated_count += 1
        
        return {
            "message": f"Successfully sent missing skills to {updated_count} students in {branch} - Section {section}",
            "updated_count": updated_count
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

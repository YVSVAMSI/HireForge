from typing import List, Dict, Optional
import json
from datetime import datetime
from enum import Enum

class NotificationType(Enum):
    WORKSHOP_RECOMMENDATION = "workshop_recommendation"
    SKILL_GAP_ALERT = "skill_gap_alert"
    RESOURCE_SUGGESTION = "resource_suggestion"
    ACHIEVEMENT = "achievement"

class NotificationTemplate:
    def __init__(self):
        self.templates = {
            NotificationType.WORKSHOP_RECOMMENDATION: {
                "subject": "🎯 Recommended Workshop: {workshop_name}",
                "body": """
Hi {student_name},

Based on your skill profile analysis, we've identified that you're missing some key skills for your target career path. We highly recommend attending the following workshop:

📚 **{workshop_name}**
- Duration: {duration_hours} hours
- Skills Covered: {skills_covered}
- Cost: ${cost}

This workshop will help you develop the skills you need to succeed in your chosen field. Don't miss this opportunity to bridge your skill gap!

Best regards,
Career Development Team
                """.strip()
            },
            NotificationType.SKILL_GAP_ALERT: {
                "subject": "⚠️ Skill Gap Analysis - Action Required",
                "body": """
Hi {student_name},

Our AI analysis of your profile has identified some important skill gaps for your target job role:

🎯 **Target Role**: {target_role}
📊 **Your Match Score**: {match_score}%

**Missing Skills:**
{missing_skills_list}

**Recommended Actions:**
1. Attend the recommended workshops
2. Complete online courses in the missing areas
3. Work on personal projects to practice these skills

We're here to help you succeed! Contact us if you need guidance on your learning path.

Best regards,
Career Development Team
                """.strip()
            },
            NotificationType.RESOURCE_SUGGESTION: {
                "subject": "📖 Personalized Learning Resources for You",
                "body": """
Hi {student_name},

We've curated some excellent learning resources specifically for your skill development needs:

{resource_list}

These resources are tailored to help you develop the skills you need for your career goals. Start with the beginner resources and work your way up!

Happy learning!
Career Development Team
                """.strip()
            },
            NotificationType.ACHIEVEMENT: {
                "subject": "🎉 Congratulations on Your Progress!",
                "body": """
Hi {student_name},

Great news! You've made significant progress in your skill development:

🏆 **Achievement**: {achievement_description}
📈 **Progress**: {progress_details}

Keep up the excellent work! You're well on your way to achieving your career goals.

Best regards,
Career Development Team
                """.strip()
            }
        }
    
    def format_notification(self, notification_type: NotificationType, **kwargs) -> Dict[str, str]:
        """Format a notification with the given parameters"""
        template = self.templates[notification_type]
        
        return {
            "subject": template["subject"].format(**kwargs),
            "body": template["body"].format(**kwargs)
        }

class NotificationService:
    def __init__(self):
        self.template_engine = NotificationTemplate()
        # In a real system, this would be a database
        self.notifications_db = []
    
    def create_workshop_notification(self, student_name: str, workshop: Dict, missing_skills: List[str]) -> Dict:
        """Create a workshop recommendation notification"""
        skills_covered = ", ".join(workshop.get("skills", []))
        missing_skills_list = ", ".join(missing_skills)
        
        return self.template_engine.format_notification(
            NotificationType.WORKSHOP_RECOMMENDATION,
            student_name=student_name,
            workshop_name=workshop.get("name", "Recommended Workshop"),
            duration_hours=workshop.get("duration_hours", 0),
            skills_covered=skills_covered,
            cost=workshop.get("cost", 0),
            missing_skills=missing_skills_list
        )
    
    def create_skill_gap_notification(self, student_name: str, target_role: str, 
                                    match_score: int, missing_skills: List[str]) -> Dict:
        """Create a skill gap alert notification"""
        missing_skills_list = "\n".join([f"• {skill}" for skill in missing_skills])
        
        return self.template_engine.format_notification(
            NotificationType.SKILL_GAP_ALERT,
            student_name=student_name,
            target_role=target_role,
            match_score=match_score,
            missing_skills_list=missing_skills_list
        )
    
    def create_resource_notification(self, student_name: str, resources: List[Dict]) -> Dict:
        """Create a resource suggestion notification"""
        resource_list = "\n\n".join([
            f"📚 **{r['title']}** ({r['platform']})\n"
            f"   Skills: {', '.join(r['skills'])}\n"
            f"   Duration: {r['duration_hours']} hours\n"
            f"   Cost: ${r['cost']}\n"
            f"   Link: {r.get('url', 'N/A')}"
            for r in resources[:3]  # Top 3 resources
        ])
        
        return self.template_engine.format_notification(
            NotificationType.RESOURCE_SUGGESTION,
            student_name=student_name,
            resource_list=resource_list
        )
    
    def create_achievement_notification(self, student_name: str, achievement: str, 
                                      progress_details: str) -> Dict:
        """Create an achievement notification"""
        return self.template_engine.format_notification(
            NotificationType.ACHIEVEMENT,
            student_name=student_name,
            achievement_description=achievement,
            progress_details=progress_details
        )
    
    def send_notification(self, student_id: str, notification: Dict, 
                         notification_type: NotificationType) -> Dict:
        """Send a notification to a student"""
        notification_record = {
            "id": f"notif_{len(self.notifications_db) + 1}",
            "student_id": student_id,
            "type": notification_type.value,
            "subject": notification["subject"],
            "body": notification["body"],
            "created_at": datetime.now().isoformat(),
            "status": "sent"
        }
        
        self.notifications_db.append(notification_record)
        return notification_record
    
    def get_student_notifications(self, student_id: str) -> List[Dict]:
        """Get all notifications for a student"""
        return [n for n in self.notifications_db if n["student_id"] == student_id]
    
    def mark_notification_read(self, notification_id: str) -> bool:
        """Mark a notification as read"""
        for notification in self.notifications_db:
            if notification["id"] == notification_id:
                notification["status"] = "read"
                return True
        return False

class TargetedNotificationService:
    def __init__(self):
        self.notification_service = NotificationService()
    
    def send_workshop_notifications(self, workshop: Dict, target_students: List[Dict]) -> List[Dict]:
        """Send workshop notifications to targeted students"""
        notifications = []
        
        for student in target_students:
            # Get student's missing skills for this workshop
            student_skills = set(student.get("skills", []))
            workshop_skills = set(workshop.get("skills", []))
            missing_skills = list(workshop_skills - student_skills)
            
            if missing_skills:  # Only send if student is missing skills covered by workshop
                notification = self.notification_service.create_workshop_notification(
                    student_name=student.get("name", "Student"),
                    workshop=workshop,
                    missing_skills=missing_skills
                )
                
                sent_notification = self.notification_service.send_notification(
                    student_id=student.get("id", ""),
                    notification=notification,
                    notification_type=NotificationType.WORKSHOP_RECOMMENDATION
                )
                
                notifications.append(sent_notification)
        
        return notifications
    
    def send_skill_gap_notifications(self, job_profile: Dict, students: List[Dict]) -> List[Dict]:
        """Send skill gap notifications to students with low match scores"""
        notifications = []
        
        for student in students:
            student_skills = set(student.get("skills", []))
            required_skills = set(job_profile.get("required_skills", []))
            
            matched_skills = student_skills.intersection(required_skills)
            missing_skills = list(required_skills - student_skills)
            match_score = int(len(matched_skills) / len(required_skills) * 100) if required_skills else 0
            
            # Send notification if match score is below 70%
            if match_score < 70:
                notification = self.notification_service.create_skill_gap_notification(
                    student_name=student.get("name", "Student"),
                    target_role=job_profile.get("title", "Target Role"),
                    match_score=match_score,
                    missing_skills=missing_skills
                )
                
                sent_notification = self.notification_service.send_notification(
                    student_id=student.get("id", ""),
                    notification=notification,
                    notification_type=NotificationType.SKILL_GAP_ALERT
                )
                
                notifications.append(sent_notification)
        
        return notifications

# Global notification service instance
_notification_service = None

def get_notification_service():
    global _notification_service
    if _notification_service is None:
        _notification_service = TargetedNotificationService()
    return _notification_service


def _resolve_db(db):
    return db.database if hasattr(db, "database") else db


async def create_notification(
    db,
    user_id: str,
    notif_type: str,
    title: str,
    message: str,
    metadata: Optional[Dict] = None,
) -> Dict:
    """Insert a persistent notification document into MongoDB."""
    database = _resolve_db(db)
    now = datetime.utcnow()
    doc = {
        "user_id": str(user_id),
        "type": notif_type,
        "title": title,
        "message": message,
        "metadata": metadata or {},
        "read": False,
        "created_at": now,
    }
    result = await database.notifications.insert_one(doc)
    return {
        "id": str(result.inserted_id),
        "user_id": doc["user_id"],
        "type": doc["type"],
        "title": doc["title"],
        "message": doc["message"],
        "metadata": doc["metadata"],
        "read": doc["read"],
        "created_at": now.isoformat(),
    }


async def dispatch_job_notifications(db, job_doc: Dict) -> int:
    """
    Iterate over student_profiles and insert a 'new_eligible_drive' notification
    ONLY for students who satisfy the job's eligibility_criteria.
    """
    from bson import ObjectId
    from app.services.eligibility import evaluate_student_eligibility

    database = _resolve_db(db)
    job_id = str(job_doc.get("_id", ""))
    company = job_doc.get("company", "Company")
    title = job_doc.get("title", "Role")
    deadline = job_doc.get("deadline")
    jd_filename = job_doc.get("jd_filename")
    jd_text = (job_doc.get("jd_text") or job_doc.get("description") or "").strip()

    notified_count = 0
    async for student_profile in database.student_profiles.find():
        user_id = student_profile.get("user_id")
        if not user_id:
            continue
        try:
            user_doc = await database.users.find_one({"_id": ObjectId(user_id)})
            if user_doc and user_doc.get("role") == "admin":
                continue
        except Exception:
            pass
        elig = evaluate_student_eligibility(student_profile, job_doc)
        if elig["eligible"]:
            msg = f"You are eligible for {title} at {company}."
            if deadline:
                msg += f" Apply before {deadline}."
            if jd_filename:
                msg += f" Official JD ({jd_filename}) is attached."
            elif jd_text:
                msg += " Official Job Description is available in Opportunities."
            await create_notification(
                database,
                user_id=user_id,
                notif_type="new_eligible_drive",
                title=f"New Eligible Drive: {company} — {title}",
                message=msg,
                metadata={
                    "job_id": job_id,
                    "company": company,
                    "title": title,
                    "jd_filename": jd_filename,
                    "has_jd": bool(jd_filename or jd_text),
                },
            )
            notified_count += 1

    return notified_count

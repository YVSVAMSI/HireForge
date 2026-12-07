from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
import base64
import os
import textwrap
from typing import Optional, List
from datetime import datetime
import asyncio


def _escape_pdf_text(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build_jd_pdf_bytes(title: str, company: str, body_text: str) -> bytes:
    """Generate a valid, text-selectable single-page PDF 1.4 document for seeded JDs."""
    raw_lines: List[str] = [
        f"{company} - Official Job Description",
        f"Role: {title}",
        "-" * 70,
    ]
    for paragraph in body_text.strip().splitlines():
        p = paragraph.strip()
        if not p:
            raw_lines.append("")
        else:
            raw_lines.extend(textwrap.wrap(p, width=82) or [""])

    content_lines = ["BT", "/F1 11 Tf", "50 760 Td", "14 TL"]
    for idx, line in enumerate(raw_lines[:46]):
        safe = _escape_pdf_text(line.encode("latin-1", "replace").decode("latin-1"))
        if idx == 0:
            content_lines.append(f"({safe}) Tj")
        else:
            content_lines.append(f"T* ({safe}) Tj")
    content_lines.append("ET")
    stream_bytes = "\n".join(content_lines).encode("latin-1")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n",
        f"4 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("latin-1") + stream_bytes + b"\nendstream\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
    pdf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1")
    )
    return bytes(pdf)

class DatabaseService:
    def __init__(self):
        # Support either MONGODB_URL or MONGO_URI env var
        self.mongo_url = os.getenv("MONGODB_URL") or os.getenv("MONGO_URI") or "mongodb://localhost:27017"
        self.database_name = "skill_gap_platform"
        
        # Async client for FastAPI
        self.async_client: Optional[AsyncIOMotorClient] = None
        self.database = None
        
        # Sync client for initialization
        self.sync_client: Optional[MongoClient] = None
        self._initialized = False
        self._connect_lock: Optional[asyncio.Lock] = None
    
    async def connect(self):
        """Connect to MongoDB"""
        if self._connect_lock is None:
            self._connect_lock = asyncio.Lock()
        async with self._connect_lock:
            if self.database is not None and self.async_client is not None:
                return
            try:
                client = AsyncIOMotorClient(
                    self.mongo_url,
                    serverSelectionTimeoutMS=5000,
                    connectTimeoutMS=5000,
                )
                # Verify connectivity before marking client/database as ready
                await client.admin.command('ping')
                self.async_client = client
                self.database = client[self.database_name]
                print("✅ Connected to MongoDB successfully")
                
                # Initialize collections and data once
                if not self._initialized:
                    await self.initialize_database()
                    self._initialized = True
                
            except Exception as e:
                self.async_client = None
                self.database = None
                print(f"❌ Failed to connect to MongoDB: {e}")
                print("💡 Check MONGODB_URL and MongoDB Atlas IP allowlist (0.0.0.0/0)")
                raise e
    
    async def disconnect(self):
        """Disconnect from MongoDB"""
        if self.async_client:
            self.async_client.close()
    
    async def initialize_database(self):
        """Initialize database with sample data"""
        try:
            # Create collections if they don't exist
            collections = [
                "users",
                "student_profiles",
                "user_sessions",
                "students",
                "admins",
                "job_profiles",
                "companies",
                "analytics",
                "notifications",
                "applications",
                "preparation_progress",
                "preparation_chats",
            ]
            
            for collection_name in collections:
                if collection_name not in await self.database.list_collection_names():
                    await self.database.create_collection(collection_name)
                    print(f"✅ Created collection: {collection_name}")
            
            # Create indexes
            await self.database.users.create_index("email", unique=True)
            await self.database.student_profiles.create_index("user_id", unique=True)
            await self.database.user_sessions.create_index("refresh_token_hash", unique=True)
            await self.database.notifications.create_index([("user_id", 1), ("read", 1), ("created_at", -1)])
            await self.database.applications.create_index([("user_id", 1), ("job_id", 1)], unique=True)
            await self.database.preparation_progress.create_index([("user_id", 1), ("job_id", 1)], unique=True)
            await self.database.preparation_chats.create_index([("user_id", 1), ("job_id", 1)], unique=True)
            
            # Initialize sample data
            await self.initialize_sample_data()
            
        except Exception as e:
            print(f"❌ Failed to initialize database: {e}")
    
    async def initialize_sample_data(self):
        """Initialize sample job profiles and companies"""
        try:
            # Sample companies
            companies = [
                {
                    "name": "TechCorp Solutions",
                    "industry": "Technology",
                    "size": "Large (1000+ employees)",
                    "location": "San Francisco, CA",
                    "description": "Leading technology company specializing in AI and cloud solutions"
                },
                {
                    "name": "DataFlow Inc",
                    "industry": "Data Analytics",
                    "size": "Medium (100-500 employees)",
                    "location": "Austin, TX",
                    "description": "Data analytics and business intelligence solutions"
                },
                {
                    "name": "CloudScale Systems",
                    "industry": "Cloud Computing",
                    "size": "Large (1000+ employees)",
                    "location": "Seattle, WA",
                    "description": "Enterprise cloud infrastructure and DevOps solutions"
                },
                {
                    "name": "StartupXYZ",
                    "industry": "Fintech",
                    "size": "Small (10-50 employees)",
                    "location": "New York, NY",
                    "description": "Innovative fintech startup focused on mobile payments"
                }
            ]
            
            # Sample job profiles with real JD PDFs and selection processes
            job_profiles = [
                {
                    "title": "Software Engineer",
                    "company": "TechCorp Solutions",
                    "required_skills": ["Python", "JavaScript", "React", "Node.js", "SQL", "AWS"],
                    "preferred_skills": ["Docker", "Kubernetes", "Machine Learning", "Git"],
                    "experience_level": "Entry-level / Fresher",
                    "salary_range": "$80,000 - $120,000",
                    "location": "San Francisco, CA",
                    "rounds": ["Applied", "Coding Assessment", "Technical Round 1", "System Design", "HR", "Offer"],
                    "eligibility_criteria": {"min_cgpa": 7.5, "min_tenth_pct": 60.0, "min_twelfth_pct": 60.0, "max_backlogs": 0},
                    "description": (
                        "TechCorp Solutions is hiring Software Engineers to build full-stack web applications and cloud services.\n\n"
                        "Responsibilities:\n"
                        "- Design and implement scalable REST APIs using Python and Node.js.\n"
                        "- Build responsive React frontend interfaces with clean state management.\n"
                        "- Write optimized SQL queries and deploy microservices on AWS.\n\n"
                        "Required Skills: Python, JavaScript, React, Node.js, SQL, AWS.\n"
                        "Preferred Skills: Docker, Kubernetes, Machine Learning, Git."
                    ),
                },
                {
                    "title": "Data Scientist",
                    "company": "DataFlow Inc",
                    "required_skills": ["Python", "Machine Learning", "SQL", "Pandas", "NumPy", "Scikit-learn"],
                    "preferred_skills": ["TensorFlow", "PyTorch", "AWS", "Docker", "Statistics"],
                    "experience_level": "Entry-level / Fresher",
                    "salary_range": "$90,000 - $130,000",
                    "location": "Austin, TX",
                    "rounds": ["Applied", "Aptitude & ML Test", "Case Study Round", "Technical Interview", "HR", "Offer"],
                    "eligibility_criteria": {"min_cgpa": 8.0, "min_tenth_pct": 65.0, "min_twelfth_pct": 65.0, "max_backlogs": 0},
                    "description": (
                        "DataFlow Inc is seeking Data Scientists to develop predictive ML models and analytical pipelines.\n\n"
                        "Responsibilities:\n"
                        "- Clean, explore, and model large tabular datasets with Pandas, NumPy, and Scikit-learn.\n"
                        "- Write complex SQL queries for feature engineering and metric tracking.\n"
                        "- Partner with product teams to evaluate model accuracy and business impact.\n\n"
                        "Required Skills: Python, Machine Learning, SQL, Pandas, NumPy, Scikit-learn.\n"
                        "Preferred Skills: TensorFlow, PyTorch, AWS, Docker, Statistics."
                    ),
                },
                {
                    "title": "DevOps Engineer",
                    "company": "CloudScale Systems",
                    "required_skills": ["AWS", "Docker", "Kubernetes", "Linux", "Python", "Terraform"],
                    "preferred_skills": ["Jenkins", "GitLab CI", "Monitoring", "Security"],
                    "experience_level": "Entry-level / Fresher",
                    "salary_range": "$100,000 - $150,000",
                    "location": "Seattle, WA",
                    "rounds": ["Applied", "Linux & Cloud Screening", "Infrastructure Lab", "Hiring Manager", "Offer"],
                    "eligibility_criteria": {"min_cgpa": 7.0, "min_tenth_pct": 60.0, "min_twelfth_pct": 60.0, "max_backlogs": 0},
                    "description": (
                        "CloudScale Systems is looking for DevOps Engineers to automate cloud infrastructure and CI/CD delivery.\n\n"
                        "Responsibilities:\n"
                        "- Provision AWS infrastructure as code using Terraform.\n"
                        "- Containerize workloads with Docker and orchestrate clusters on Kubernetes.\n"
                        "- Automate observability, Linux system hardening, and deployment pipelines.\n\n"
                        "Required Skills: AWS, Docker, Kubernetes, Linux, Python, Terraform.\n"
                        "Preferred Skills: Jenkins, GitLab CI, Monitoring, Security."
                    ),
                },
                {
                    "title": "Frontend Developer",
                    "company": "StartupXYZ",
                    "required_skills": ["React", "JavaScript", "HTML", "CSS", "Git"],
                    "preferred_skills": ["TypeScript", "Redux", "Webpack", "Testing"],
                    "experience_level": "Junior (0-2 years)",
                    "salary_range": "$60,000 - $80,000",
                    "location": "New York, NY",
                    "rounds": ["Applied", "UI Assignment", "Frontend Technical Round", "Founder Chat", "Offer"],
                    "eligibility_criteria": {"min_cgpa": 6.5, "min_tenth_pct": 55.0, "min_twelfth_pct": 55.0, "max_backlogs": 1},
                    "description": (
                        "StartupXYZ is hiring Frontend Developers to craft fast, accessible fintech web experiences.\n\n"
                        "Responsibilities:\n"
                        "- Build reusable UI components in React, JavaScript, HTML, and CSS.\n"
                        "- Collaborate via Git and optimize bundle performance and responsiveness.\n"
                        "- Integrate REST APIs cleanly with reliable client-side error states.\n\n"
                        "Required Skills: React, JavaScript, HTML, CSS, Git.\n"
                        "Preferred Skills: TypeScript, Redux, Webpack, Testing."
                    ),
                },
                {
                    "title": "Backend Developer",
                    "company": "TechCorp Solutions",
                    "required_skills": ["Python", "Django", "PostgreSQL", "REST APIs", "AWS"],
                    "preferred_skills": ["FastAPI", "Redis", "Microservices", "Testing"],
                    "experience_level": "Entry-level / Fresher",
                    "salary_range": "$85,000 - $115,000",
                    "location": "San Francisco, CA",
                    "rounds": ["Applied", "DSA & SQL Screening", "Backend Design Round", "HR", "Offer"],
                    "eligibility_criteria": {"min_cgpa": 7.5, "min_tenth_pct": 60.0, "min_twelfth_pct": 60.0, "max_backlogs": 0},
                    "description": (
                        "TechCorp Solutions is looking for Backend Developers to power high-throughput APIs and databases.\n\n"
                        "Responsibilities:\n"
                        "- Design relational schemas and optimize queries in PostgreSQL.\n"
                        "- Build reliable REST APIs with Python, Django, or FastAPI.\n"
                        "- Implement caching, automated tests, and cloud deployments on AWS.\n\n"
                        "Required Skills: Python, Django, PostgreSQL, REST APIs, AWS.\n"
                        "Preferred Skills: FastAPI, Redis, Microservices, Testing."
                    ),
                },
            ]
            
            # Insert companies
            for company in companies:
                existing = await self.database.companies.find_one({"name": company["name"]})
                if not existing:
                    await self.database.companies.insert_one(company)
                    print(f"✅ Added company: {company['name']}")
            
            # Insert or backfill JD PDFs on the 5 seeded job profiles
            for job in job_profiles:
                safe_company = job["company"].replace(" ", "_")
                safe_title = job["title"].replace(" ", "_")
                jd_filename = f"{safe_company}_{safe_title}_JD.pdf"
                pdf_bytes = build_jd_pdf_bytes(job["title"], job["company"], job["description"])
                jd_file_b64 = base64.b64encode(pdf_bytes).decode("ascii")

                job_payload = {
                    **job,
                    "jd_text": job["description"],
                    "jd_filename": jd_filename,
                    "jd_content_type": "application/pdf",
                    "jd_file_b64": jd_file_b64,
                }

                existing = await self.database.job_profiles.find_one({
                    "title": job["title"], 
                    "company": job["company"]
                })
                if not existing:
                    await self.database.job_profiles.insert_one(job_payload)
                    print(f"✅ Added job profile with JD PDF: {job['title']} at {job['company']}")
                elif not existing.get("jd_file_b64") or not existing.get("jd_text"):
                    await self.database.job_profiles.update_one(
                        {"_id": existing["_id"]},
                        {
                            "$set": {
                                "jd_text": job["description"],
                                "jd_filename": jd_filename,
                                "jd_content_type": "application/pdf",
                                "jd_file_b64": jd_file_b64,
                                "description": existing.get("description") or job["description"],
                                "rounds": existing.get("rounds") or job["rounds"],
                                "eligibility_criteria": existing.get("eligibility_criteria") or job["eligibility_criteria"],
                            }
                        },
                    )
                    print(f"✅ Backfilled JD PDF for seeded job: {job['title']} at {job['company']}")
            
            print("✅ Sample data initialization completed")

            # Ensure default admin exists for demo
            from passlib.context import CryptContext
            pwd = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
            admin_email = "admin@college.edu"
            existing_admin = await self.database.users.find_one({"email": admin_email})
            if not existing_admin:
                await self.database.users.insert_one({
                    "email": admin_email,
                    "password": pwd.hash("admin123"),
                    "name": "College Administrator",
                    "role": "admin",
                    "created_at": datetime.utcnow(),
                    "is_active": True,
                })
                print("✅ Created default admin: admin@college.edu / admin123")
            
        except Exception as e:
            print(f"❌ Failed to initialize sample data: {e}")
    
    async def get_collection(self, collection_name: str):
        """Get a collection from the database"""
        return self.database[collection_name]

# Global database instance
db_service = DatabaseService()

async def get_database():
    """Get database service instance"""
    if db_service.database is None:
        await db_service.connect()
    return db_service

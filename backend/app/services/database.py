from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
import os
from typing import Optional
from datetime import datetime
import asyncio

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
            
            # Sample job profiles
            job_profiles = [
                {
                    "title": "Software Engineer",
                    "company": "TechCorp Solutions",
                    "required_skills": ["Python", "JavaScript", "React", "Node.js", "SQL", "AWS"],
                    "preferred_skills": ["Docker", "Kubernetes", "Machine Learning", "Git"],
                    "experience_level": "Mid-level (2-5 years)",
                    "salary_range": "$80,000 - $120,000",
                    "location": "San Francisco, CA",
                    "description": "Full-stack development role focusing on web applications and cloud services"
                },
                {
                    "title": "Data Scientist",
                    "company": "DataFlow Inc",
                    "required_skills": ["Python", "Machine Learning", "SQL", "Pandas", "NumPy", "Scikit-learn"],
                    "preferred_skills": ["TensorFlow", "PyTorch", "AWS", "Docker", "Statistics"],
                    "experience_level": "Mid-level (2-5 years)",
                    "salary_range": "$90,000 - $130,000",
                    "location": "Austin, TX",
                    "description": "Data analysis and machine learning model development"
                },
                {
                    "title": "DevOps Engineer",
                    "company": "CloudScale Systems",
                    "required_skills": ["AWS", "Docker", "Kubernetes", "Linux", "Python", "Terraform"],
                    "preferred_skills": ["Jenkins", "GitLab CI", "Monitoring", "Security"],
                    "experience_level": "Senior (5+ years)",
                    "salary_range": "$100,000 - $150,000",
                    "location": "Seattle, WA",
                    "description": "Infrastructure automation and cloud platform management"
                },
                {
                    "title": "Frontend Developer",
                    "company": "StartupXYZ",
                    "required_skills": ["React", "JavaScript", "HTML", "CSS", "Git"],
                    "preferred_skills": ["TypeScript", "Redux", "Webpack", "Testing"],
                    "experience_level": "Junior (0-2 years)",
                    "salary_range": "$60,000 - $80,000",
                    "location": "New York, NY",
                    "description": "User interface development for fintech applications"
                },
                {
                    "title": "Backend Developer",
                    "company": "TechCorp Solutions",
                    "required_skills": ["Python", "Django", "PostgreSQL", "REST APIs", "AWS"],
                    "preferred_skills": ["FastAPI", "Redis", "Microservices", "Testing"],
                    "experience_level": "Mid-level (2-5 years)",
                    "salary_range": "$85,000 - $115,000",
                    "location": "San Francisco, CA",
                    "description": "Backend API development and database management"
                }
            ]
            
            # Insert companies
            for company in companies:
                existing = await self.database.companies.find_one({"name": company["name"]})
                if not existing:
                    await self.database.companies.insert_one(company)
                    print(f"✅ Added company: {company['name']}")
            
            # Insert job profiles
            for job in job_profiles:
                existing = await self.database.job_profiles.find_one({
                    "title": job["title"], 
                    "company": job["company"]
                })
                if not existing:
                    await self.database.job_profiles.insert_one(job)
                    print(f"✅ Added job profile: {job['title']} at {job['company']}")
            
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

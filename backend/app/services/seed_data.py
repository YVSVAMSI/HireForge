"""
Seed data service to populate the database with sample data
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from datetime import datetime
import json
import os

# Password hashing (align with auth service)
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# Sample data
SAMPLE_COMPANIES = [
    {
        "name": "TechCorp Solutions",
        "industry": "Technology",
        "size": "500-1000 employees",
        "location": "San Francisco, CA",
        "description": "Leading technology company specializing in cloud computing and AI solutions.",
        "website": "https://techcorp.com",
        "founded": 2010
    },
    {
        "name": "DataFlow Analytics",
        "industry": "Data Science",
        "size": "100-500 employees", 
        "location": "New York, NY",
        "description": "Data analytics company focused on machine learning and business intelligence.",
        "website": "https://dataflow.com",
        "founded": 2015
    },
    {
        "name": "CloudScale Technologies",
        "industry": "Cloud Computing",
        "size": "1000+ employees",
        "location": "Seattle, WA", 
        "description": "Cloud infrastructure and DevOps solutions provider.",
        "website": "https://cloudscale.com",
        "founded": 2008
    },
    {
        "name": "StartupXYZ",
        "industry": "Fintech",
        "size": "50-100 employees",
        "location": "Austin, TX",
        "description": "Innovative fintech startup focused on mobile payments and blockchain.",
        "website": "https://startupxyz.com",
        "founded": 2020
    },
    {
        "name": "AI Innovations Inc",
        "industry": "Artificial Intelligence",
        "size": "200-500 employees",
        "location": "Boston, MA",
        "description": "AI research and development company specializing in natural language processing.",
        "website": "https://aiinnovations.com",
        "founded": 2017
    }
]

SAMPLE_JOBS = [
    {
        "title": "Software Engineer",
        "company": "TechCorp Solutions",
        "location": "San Francisco, CA",
        "experience_level": "Mid-level (2-4 years)",
        "employment_type": "Full-time",
        "salary_range": "$90,000 - $130,000",
        "description": "We are looking for a talented Software Engineer to join our development team. You will be responsible for designing, developing, and maintaining scalable web applications using modern technologies.",
        "required_skills": [
            "Python", "JavaScript", "React", "Node.js", "SQL", "Git", "REST APIs", "Docker"
        ],
        "preferred_skills": [
            "AWS", "TypeScript", "MongoDB", "Kubernetes", "Microservices", "Agile"
        ],
        "benefits": [
            "Health insurance", "401k matching", "Flexible work hours", "Remote work options"
        ],
        "application_deadline": "2024-03-15",
        "posted_date": "2024-02-01"
    },
    {
        "title": "Data Scientist",
        "company": "DataFlow Analytics", 
        "location": "New York, NY",
        "experience_level": "Mid-level (3-5 years)",
        "employment_type": "Full-time",
        "salary_range": "$100,000 - $140,000",
        "description": "Join our data science team to build machine learning models and derive insights from large datasets. You will work on cutting-edge projects in predictive analytics and recommendation systems.",
        "required_skills": [
            "Python", "Machine Learning", "Pandas", "NumPy", "Scikit-learn", "SQL", "Statistics", "Data Visualization"
        ],
        "preferred_skills": [
            "TensorFlow", "PyTorch", "AWS", "Docker", "Jupyter", "Apache Spark", "Deep Learning"
        ],
        "benefits": [
            "Health insurance", "Stock options", "Learning budget", "Conference attendance"
        ],
        "application_deadline": "2024-03-20",
        "posted_date": "2024-02-05"
    },
    {
        "title": "DevOps Engineer",
        "company": "CloudScale Technologies",
        "location": "Seattle, WA",
        "experience_level": "Senior (5+ years)",
        "employment_type": "Full-time", 
        "salary_range": "$120,000 - $160,000",
        "description": "We need an experienced DevOps Engineer to manage our cloud infrastructure and CI/CD pipelines. You will work with cutting-edge cloud technologies and automation tools.",
        "required_skills": [
            "AWS", "Docker", "Kubernetes", "Terraform", "Jenkins", "Linux", "Bash", "Monitoring"
        ],
        "preferred_skills": [
            "Azure", "GCP", "Ansible", "Prometheus", "Grafana", "ELK Stack", "Security"
        ],
        "benefits": [
            "Health insurance", "401k matching", "Flexible PTO", "Home office setup"
        ],
        "application_deadline": "2024-03-25",
        "posted_date": "2024-02-10"
    },
    {
        "title": "Frontend Developer",
        "company": "StartupXYZ",
        "location": "Austin, TX",
        "experience_level": "Junior to Mid-level (1-3 years)",
        "employment_type": "Full-time",
        "salary_range": "$70,000 - $100,000", 
        "description": "Join our fast-growing startup as a Frontend Developer. You will build beautiful, responsive user interfaces for our fintech applications using modern web technologies.",
        "required_skills": [
            "React", "JavaScript", "HTML", "CSS", "Git", "Responsive Design", "UI/UX"
        ],
        "preferred_skills": [
            "TypeScript", "Next.js", "Tailwind CSS", "Figma", "Testing", "Webpack"
        ],
        "benefits": [
            "Health insurance", "Stock options", "Flexible hours", "Learning opportunities"
        ],
        "application_deadline": "2024-03-30",
        "posted_date": "2024-02-15"
    },
    {
        "title": "Backend Developer",
        "company": "AI Innovations Inc",
        "location": "Boston, MA",
        "experience_level": "Mid-level (2-4 years)",
        "employment_type": "Full-time",
        "salary_range": "$85,000 - $120,000",
        "description": "We are seeking a Backend Developer to build robust APIs and microservices for our AI platform. You will work with Python, databases, and cloud technologies.",
        "required_skills": [
            "Python", "FastAPI", "SQL", "PostgreSQL", "REST APIs", "Git", "Testing", "Linux"
        ],
        "preferred_skills": [
            "Docker", "AWS", "Redis", "Celery", "GraphQL", "Microservices", "CI/CD"
        ],
        "benefits": [
            "Health insurance", "401k matching", "Research time", "Conference budget"
        ],
        "application_deadline": "2024-04-01",
        "posted_date": "2024-02-20"
    }
]

SAMPLE_ADMIN = {
    "email": "admin@college.edu",
    "password": "admin123",
    "name": "College Administrator",
    "role": "admin"
}

async def seed_database():
    """Seed the database with sample data"""
    try:
        # Connect to MongoDB
        client = AsyncIOMotorClient("mongodb://localhost:27017")
        db = client.skill_gap_platform
        
        # Clear existing data
        print("🧹 Clearing existing data...")
        await db.companies.delete_many({})
        await db.jobs.delete_many({})
        await db.users.delete_many({})
        
        # Insert companies
        print("🏢 Inserting companies...")
        companies_result = await db.companies.insert_many(SAMPLE_COMPANIES)
        print(f"✅ Inserted {len(companies_result.inserted_ids)} companies")
        
        # Insert jobs
        print("💼 Inserting job profiles...")
        jobs_result = await db.jobs.insert_many(SAMPLE_JOBS)
        print(f"✅ Inserted {len(jobs_result.inserted_ids)} job profiles")
        
        # Create admin user
        print("👨‍💼 Creating admin user...")
        admin_data = SAMPLE_ADMIN.copy()
        admin_data["password"] = pwd_context.hash(admin_data["password"])
        admin_data["created_at"] = datetime.utcnow()
        
        await db.users.insert_one(admin_data)
        print("✅ Admin user created")
        
        # Create some sample students
        print("👨‍🎓 Creating sample students...")
        sample_students = [
            {
                "email": "john.doe@student.edu",
                "password": pwd_context.hash("password123"),
                "name": "John Doe",
                "role": "student",
                "created_at": datetime.utcnow()
            },
            {
                "email": "jane.smith@student.edu", 
                "password": pwd_context.hash("password123"),
                "name": "Jane Smith",
                "role": "student",
                "created_at": datetime.utcnow()
            },
            {
                "email": "mike.johnson@student.edu",
                "password": pwd_context.hash("password123"),
                "name": "Mike Johnson", 
                "role": "student",
                "created_at": datetime.utcnow()
            }
        ]
        
        students_result = await db.users.insert_many(sample_students)
        print(f"✅ Created {len(students_result.inserted_ids)} sample students")
        
        print("\n🎉 Database seeding completed successfully!")
        print("\n📊 Summary:")
        print(f"   Companies: {len(SAMPLE_COMPANIES)}")
        print(f"   Job Profiles: {len(SAMPLE_JOBS)}")
        print(f"   Admin Users: 1")
        print(f"   Sample Students: {len(sample_students)}")
        print("\n🔐 Admin Login:")
        print("   Email: admin@college.edu")
        print("   Password: admin123")
        print("\n👨‍🎓 Sample Student Logins:")
        for student in sample_students:
            print(f"   Email: {student['email']}")
            print("   Password: password123")
        
        client.close()
        
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(seed_database())

"""
Seed data service to populate the database with sample data
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from datetime import datetime
import os

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

SAMPLE_COMPANIES = [
    {
        "name": "TechCorp Solutions",
        "industry": "Technology",
        "size": "500-1000 employees",
        "location": "San Francisco, CA",
        "description": "Leading technology company specializing in cloud computing and AI solutions.",
        "website": "https://techcorp.com",
        "founded": 2010,
    },
    {
        "name": "DataFlow Analytics",
        "industry": "Data Science",
        "size": "100-500 employees",
        "location": "New York, NY",
        "description": "Data analytics company focused on machine learning and business intelligence.",
        "website": "https://dataflow.com",
        "founded": 2015,
    },
    {
        "name": "CloudScale Technologies",
        "industry": "Cloud Computing",
        "size": "1000+ employees",
        "location": "Seattle, WA",
        "description": "Cloud infrastructure and DevOps solutions provider.",
        "website": "https://cloudscale.com",
        "founded": 2008,
    },
    {
        "name": "StartupXYZ",
        "industry": "Fintech",
        "size": "50-100 employees",
        "location": "Austin, TX",
        "description": "Innovative fintech startup focused on mobile payments and blockchain.",
        "website": "https://startupxyz.com",
        "founded": 2020,
    },
    {
        "name": "AI Innovations Inc",
        "industry": "Artificial Intelligence",
        "size": "200-500 employees",
        "location": "Boston, MA",
        "description": "AI research and development company specializing in natural language processing.",
        "website": "https://aiinnovations.com",
        "founded": 2017,
    },
]

SAMPLE_JOBS = [
    {
        "title": "Software Engineer",
        "company": "TechCorp Solutions",
        "location": "San Francisco, CA",
        "experience_level": "Mid-level (2-4 years)",
        "employment_type": "Full-time",
        "salary_range": "$90,000 - $130,000",
        "description": "We are looking for a talented Software Engineer to join our development team.",
        "required_skills": ["Python", "JavaScript", "React", "Node.js", "SQL", "Git", "REST APIs", "Docker"],
        "preferred_skills": ["AWS", "TypeScript", "MongoDB", "Kubernetes", "Microservices", "Agile"],
    },
    {
        "title": "Data Scientist",
        "company": "DataFlow Analytics",
        "location": "New York, NY",
        "experience_level": "Mid-level (3-5 years)",
        "employment_type": "Full-time",
        "salary_range": "$100,000 - $140,000",
        "description": "Join our data science team to build machine learning models.",
        "required_skills": ["Python", "Machine Learning", "Pandas", "NumPy", "Scikit-learn", "SQL", "Statistics", "Data Visualization"],
        "preferred_skills": ["TensorFlow", "PyTorch", "AWS", "Docker", "Jupyter", "Apache Spark", "Deep Learning"],
    },
    {
        "title": "DevOps Engineer",
        "company": "CloudScale Technologies",
        "location": "Seattle, WA",
        "experience_level": "Senior (5+ years)",
        "employment_type": "Full-time",
        "salary_range": "$120,000 - $160,000",
        "description": "Manage cloud infrastructure and CI/CD pipelines.",
        "required_skills": ["AWS", "Docker", "Kubernetes", "Terraform", "Jenkins", "Linux", "Bash", "Monitoring"],
        "preferred_skills": ["Azure", "GCP", "Ansible", "Prometheus", "Grafana", "ELK Stack", "Security"],
    },
    {
        "title": "Frontend Developer",
        "company": "StartupXYZ",
        "location": "Austin, TX",
        "experience_level": "Junior to Mid-level (1-3 years)",
        "employment_type": "Full-time",
        "salary_range": "$70,000 - $100,000",
        "description": "Build responsive user interfaces for fintech applications.",
        "required_skills": ["React", "JavaScript", "HTML", "CSS", "Git", "Responsive Design", "UI/UX"],
        "preferred_skills": ["TypeScript", "Next.js", "Tailwind CSS", "Figma", "Testing", "Webpack"],
    },
    {
        "title": "Backend Developer",
        "company": "AI Innovations Inc",
        "location": "Boston, MA",
        "experience_level": "Mid-level (2-4 years)",
        "employment_type": "Full-time",
        "salary_range": "$85,000 - $120,000",
        "description": "Build robust APIs and microservices for our AI platform.",
        "required_skills": ["Python", "FastAPI", "SQL", "PostgreSQL", "REST APIs", "Git", "Testing", "Linux"],
        "preferred_skills": ["Docker", "AWS", "Redis", "Celery", "GraphQL", "Microservices", "CI/CD"],
    },
]

# Database Seeding Function
async def seed_database():
    """Seed the database with sample data (upserts)."""
    try:
        mongo_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
        client = AsyncIOMotorClient(mongo_url)
        db = client.skill_gap_platform

        print("🏢 Upserting companies...")
        for company in SAMPLE_COMPANIES:
            await db.companies.update_one({"name": company["name"]}, {"$set": company}, upsert=True)

        print("💼 Upserting job profiles...")
        for job in SAMPLE_JOBS:
            await db.job_profiles.update_one(
                {"title": job["title"], "company": job["company"]},
                {"$set": job},
                upsert=True,
            )

        print("\n🎉 Database seeding completed successfully!")
        client.close()

    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(seed_database())

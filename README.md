# AI-Driven Skill-Match and Professional Development Platform

An advanced AI-first application that serves as a skill-gap analysis and targeted professional development platform for students, managed by College Admins. The platform leverages sophisticated NLP models for skill extraction, analysis, and personalized recommendations.

## 🚀 Key Features

### For Students
- **Advanced Resume Analysis**: Upload PDF/DOCX resumes for comprehensive skill extraction
- **AI-Powered Skill Detection**: 
  - Technical skills extraction with confidence scoring
  - Soft skills identification (leadership, teamwork, communication, etc.)
  - Project and experience recognition
- **Enhanced ATS Scoring**: Multi-dimensional analysis including:
  - Keyword density analysis
  - Section structure evaluation
  - Metrics and achievement detection
  - Skills presentation assessment
- **Personalized Learning Paths**: AI-recommended resources based on skill gaps
- **Interactive Dashboard**: Tabbed interface showing overview, skills analysis, and recommendations

### For College Admins
- **Job Profile Management**: Create target job profiles with required skills
- **Advanced Gap Analysis**: Compare student skills against job requirements
- **Workshop Recommendations**: AI-powered suggestions for skill development
- **Targeted Notifications**: Send personalized messages to students based on skill gaps
- **Analytics Dashboard**: Comprehensive insights including:
  - Skill distribution across student body
  - ATS score analytics
  - Top skills frequency analysis
  - Performance metrics

## 🧠 AI/ML Models

### 1. Advanced Skill Extraction Engine
- **Multi-Method Approach**:
  - Direct keyword matching for exact skills
  - Versioned technology detection (e.g., "Python 3.8", "React 18")
  - Semantic similarity matching using sentence transformers
- **Skill Categorization**:
  - Technical skills (programming languages, frameworks, tools)
  - Soft skills (leadership, teamwork, communication)
  - Project experience and achievements
- **Confidence Scoring**: Each extracted skill includes confidence levels

### 2. Enhanced ATS Scoring System
- **Keyword Analysis**: Action verbs, quantifiers, technical indicators
- **Structure Evaluation**: Resume sections, contact information
- **Metrics Detection**: Numbers, percentages, achievement indicators
- **Skills Assessment**: Technical skill diversity and presentation
- **Comprehensive Scoring**: 100-point scale with detailed breakdown

### 3. Resource Recommendation Engine
- **Personalized Learning Paths**: Based on missing skills and current abilities
- **Multi-Platform Resources**: Courses, certifications, tutorials, books
- **Difficulty Progression**: Beginner → Intermediate → Advanced
- **Cost and Time Estimation**: Practical planning information

### 4. Notification System
- **Targeted Messaging**: Workshop recommendations for specific skill gaps
- **Template Engine**: Professional, personalized communication
- **Multi-Type Notifications**: Workshop alerts, skill gap warnings, resource suggestions

## 🛠 Technical Architecture

### Backend (FastAPI)
- **Enhanced Services**:
  - `extractor.py`: Advanced NLP skill extraction
  - `ats.py`: Sophisticated ATS scoring
  - `recommender.py`: AI-powered resource recommendations
  - `notification.py`: Targeted messaging system
  - `mapper.py`: Skill standardization and semantic matching
- **APIs**:
  - Student resume upload and analysis
  - Admin job profile management
  - Gap analysis and workshop recommendations
  - Analytics and reporting
  - Notification management

### Frontend (React)
- **Student Dashboard**: 
  - Tabbed interface (Overview, Skills, Recommendations)
  - Visual skill categorization
  - Interactive learning path display
- **Admin Dashboard**:
  - Job management interface
  - Analytics visualization
  - Notification controls
- **Responsive Design**: Modern, intuitive user interface

### AI/ML Stack
- **Sentence Transformers**: Semantic similarity matching
- **Scikit-learn**: Machine learning utilities
- **RapidFuzz**: Fuzzy string matching
- **NumPy**: Numerical computations
- **Custom NLP Models**: Specialized skill extraction algorithms

## 📊 Data Models

### Student Profile
```json
{
  "id": "student_uuid",
  "name": "Student Name",
  "raw_text": "extracted_resume_text",
  "extracted": [
    {
      "text": "Python",
      "category": "TECHNICAL",
      "confidence": 0.9,
      "method": "direct_match"
    }
  ],
  "canonical": [
    {
      "skill": "Python",
      "score": 0.95,
      "method": "semantic"
    }
  ],
  "ats": {
    "score": 85,
    "breakdown": {...},
    "suggestions": [...]
  },
  "recommendations": {
    "status": "learning_needed",
    "missing_skills": [...],
    "learning_path": {...},
    "workshop_recommendations": [...]
  }
}
```

### Job Profile
```json
{
  "id": "job_uuid",
  "title": "Data Scientist",
  "required_skills": ["Python", "Machine Learning", "SQL"],
  "weights": {}
}
```

## 🛠 Technology & DevOps Stack

- **Frontend**: React (SPA), Tailwind CSS (Premium dashboard UI layout), Axios
- **Backend**: FastAPI (Python), Motor (Async MongoDB), PyJWT (Auth), Pydantic
- **Databases**: MongoDB (Storage), Redis (Caching)
- **AI/ML**: LangChain & FAISS (RAG Chatbot), Sentence Transformers (Semantic Similarity matching), Google Gemini API (Mock Interview reviews & Resume Optimization)
- **DevOps**: Docker, Docker Compose, GitHub Actions (CI/CD)
- **QA/Testing**: Pytest (automated unit & integration tests)

---

## 🚀 Installation & Local Launch

### Option 1: Docker Compose (Recommended)
You can build and start the frontend, backend, MongoDB database, and Redis cache with a single command:

```bash
# Build and start all services
docker compose up --build
```
Once started:
- **Frontend Portal**: http://localhost:3000
- **FastAPI API**: http://localhost:8000
- **API Swagger Docs**: http://localhost:8000/docs

### Option 2: Manual Shell Script Setup
Ensure MongoDB is installed and running locally, then execute:
```bash
chmod +x start_platform_final.sh
./start_platform_final.sh
```

---

## 🧪 Automated Testing

We use Pytest to execute backend tests verifying Auth, Parsing, Semantic Matching, and RAG.

```bash
# Run pytest tests using the workspace virtual environment
./venv311/bin/python -m pytest backend/tests/
```

---

## 🤖 Core AI Platform Features

1. **RAG-based AI Career Assistant**: Chat window remembering previous discussions, querying custom resumes and databases with FAISS vector store. Shows sources references.
2. **Semantic Job Matching**: Upload plain-text descriptions or check pre-populated jobs. Scores student compatibility using Sentence Transformers.
3. **AI Resume Optimizer**: Input target roles and get weak bullet points rewritten with strong action verbs and quantified achievements.
4. **Interactive Mock Interviews**: Generate 5 role-based questions. Submit textual answers for immediate score, feedback, strengths, and weaknesses evaluated by Gemini.
5. **GitHub Portfolio Analyzer**: Analyzes public repos, README quality, language distribution, consistency, and compares it with resume claims to output suggestions.

---

## 🚀 Cloud Deployment

### Frontend (React)
Deploy the React frontend on **Vercel** or **Netlify**:
1. Connect GitHub repository.
2. Set Build Command: `npm run build`
3. Set Publish Directory: `build`

### Backend (FastAPI) & Database
Deploy the backend on **Render**, **Railway**, **Azure**, or **AWS**:
1. Connect repository.
2. Set Environment Variables (`MONGODB_URL`, `REDIS_URL`, `GEMINI_API_KEY`, `SECRET_KEY`).
3. Deploy MongoDB using a managed service like **MongoDB Atlas** and Redis using **Upstash**.

---

## 🛡️ CI/CD Pipeline
GitHub Actions automatically runs quality checks on every push to `main` or `master`:
- Installs dependencies and runs the Pytest suite.
- Checks frontend static compilations.
- Verifies Docker builds succeed for both frontend and backend.

---

**Built with ❤️ for educational institutions and career development**

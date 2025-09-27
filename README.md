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

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Node.js 14+
- npm or yarn

### Installation

1. **Backend Setup**:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

2. **Frontend Setup**:
```bash
cd frontend
npm install
npm start
```

3. **Access the Application**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Usage

#### For Students:
1. Upload your resume (PDF/DOCX)
2. View your AI-generated skill analysis
3. Check your ATS score and improvement suggestions
4. Explore personalized learning recommendations

#### For Admins:
1. Create job profiles with required skills
2. Run gap analysis to identify skill deficiencies
3. Generate workshop recommendations
4. Send targeted notifications to students
5. View analytics and insights

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the backend directory:
```
# Optional: Customize model settings
SENTENCE_TRANSFORMER_MODEL=all-MiniLM-L6-v2
ATS_SCORE_WEIGHTS={"keyword": 0.25, "section": 0.20, "metrics": 0.20, "skills": 0.20, "length": 0.15}
```

### Customizing Skills Database
Edit `models/canonical_skills.json` to add or modify the canonical skills list.

### Adding Learning Resources
Modify the `learning_resources` list in `backend/app/services/recommender.py` to add new courses, certifications, or learning materials.

## 📈 Performance Metrics

The platform provides comprehensive analytics:
- **Skill Distribution**: Technical vs soft skills across student body
- **ATS Score Distribution**: Performance levels (Excellent, Good, Fair, Poor)
- **Top Skills Analysis**: Most common skills among students
- **Gap Analysis**: Missing skills frequency for specific job roles

## 🔮 Future Enhancements

- **Real-time Learning Progress Tracking**
- **Integration with Learning Management Systems**
- **Advanced NLP Models** (BERT, GPT-based extraction)
- **Machine Learning Model Training** on historical data
- **Mobile Application**
- **Integration with Professional Networks** (LinkedIn, GitHub)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- FastAPI for the robust backend framework
- React for the modern frontend
- Sentence Transformers for semantic analysis
- The open-source community for various ML libraries

---

**Built with ❤️ for educational institutions and career development**

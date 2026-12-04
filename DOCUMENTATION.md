# CAREER CO-PILOT (HIREFORGE) - TECHNICAL DOCUMENTATION
This document provides complete, accurate, code-based documentation of the Career Co-Pilot (HireForge) platform. It strictly analyzes the current implementation, differentiating between fully functional backend logic and mock/demo frontend UI state.

---

## 1. PROJECT OVERVIEW

- **Project Name:** Career Co-Pilot (HireForge)
- **Purpose of the application:** A platform designed to bridge the gap between student skills and industry requirements, helping students track their placements and improve their career readiness.
- **Problem it solves:** Students lack clear visibility into how their resumes match job descriptions and what specific skills they are missing to clear interviews.
- **Target Users:** College Students (and theoretically College Placement Administrators, though the Admin side is currently unimplemented).
- **Main Use Case:** A student signs up, uploads their general resume, views available company jobs, checks their resume fit for a specific job, and (in UI theory) applies and tracks their interview rounds.
- **Overall Architecture:** Single Page Application (SPA) communicating via REST API to a Python backend, with data stored in a NoSQL database.

**Technology Stack:**
- **Frontend:** React.js, React Router, TailwindCSS, Axios
- **Backend:** FastAPI (Python), Uvicorn, Passlib (bcrypt), python-jose (JWT)
- **Database:** MongoDB Atlas (Motor for async Python)
- **File Storage:** Local filesystem (`backend/uploaded_resumes/`)
- **External APIs/Services:** Google Gemini API (for AI assistant)
- **AI/LLM Integration:** `sentence_transformers` (local NLP for semantic matching) and `google.generativeai` (for the RAG assistant).

**High-Level Architecture:**
```text
      User
       ↓
React Frontend (Vercel)
       ↓
REST API (FastAPI on Render)
       ↓
Authentication (JWT) & Business Logic
       ↓
MongoDB Atlas & Local File System
```

---

## 2. COMPLETE USER JOURNEY

**1. Registration:** User submits Name, Email, Password on `/register`. Handled by `AuthContext.js` calling `POST /api/auth/register`.
**2. Login:** Automatically called after registration. Handled by `POST /api/auth/login`. Token stored in `localStorage`.
**3. Profile Setup (Onboarding):** New users are redirected to `/profile/setup`. They enter college, GitHub, LeetCode, and upload a General Resume.
**4. General Resume Parsing:** Upload hits `POST /api/upload_resume`. Backend parses PDF/DOCX and saves extracted structured data to MongoDB.
**5. Home Page (`/`):** Displays career readiness, static statistics, and dynamic action plans based on the user's role.
**6. Workspace (`/workspace`):** The central dashboard.
**7. Viewing Opportunities:** The "Opportunities" tab fetches companies and jobs via `GET /api/jobs` and `GET /api/companies`.
**8. Application Resume Fit:** User selects a job and clicks "Check Resume Fit". Calls `POST /api/jobs/{id}/match` to run semantic AI comparison.
**9. Applying (MOCK):** User clicks "Submit Application". **(PARTIALLY IMPLEMENTED)** This updates the React frontend state (`setApplications`), but there is no backend API to save the application.
**10. Tracking Rounds (MOCK):** User tracks interview rounds in the "Applications" tab. Again, strictly frontend React state.
**11. Logout:** Hits `POST /api/auth/logout`.

---

## 3. AUTHENTICATION & AUTHORIZATION

- **Implementation:** Custom JWT Bearer Token Auth.
- **Registration:** `POST /api/auth/register` hashes passwords using `passlib` (pbkdf2_sha256/bcrypt default) and stores in MongoDB `users` collection.
- **Login:** `POST /api/auth/login` verifies password, generates an `access_token` (returned in JSON payload) and a `refresh_token` (set as an HttpOnly cookie).
- **Token Storage:** Frontend saves `access_token` in `localStorage`.
- **Token Validation:** Backend `get_current_user` dependency in `dependencies.py` extracts the Bearer token from the `Authorization` header, decodes it using `python-jose`, and fetches the user from DB.
- **Protected Routes:** Frontend uses `<ProtectedRoute>` wrapper. Backend injects `Depends(get_current_user)`.
- **User Isolation:** All user-specific backend queries (e.g., fetching dashboard) use `current_user["id"]` from the decoded JWT to ensure users cannot access other students' data.

---

## 4. STUDENT PROFILE SYSTEM

The student profile is divided across two MongoDB collections:
1. `users`: Basic auth details (`name`, `email`, `role`, `profile_setup_completed`).
2. `student_profiles`: Detailed career data.

**Profile Fields (Stored in DB):**
- `full_name`, `email`, `phone`
- `college_name`
- `github`, `linkedin`, `leetcode`, `portfolio`
- `target_role`, `target_level`
- `resume` (Nested dictionary containing parsed resume text, ATS score, and structured skill arrays).

**Workflow:** Collected at `/profile/setup`. The frontend calls `POST /api/upload_resume` with FormData (including the physical file and the `career_goal`). The backend processes the resume and saves the entire profile to MongoDB.

---

## 5. RESUME SYSTEM

The application explicitly distinguishes between two types of resumes:

**A. GENERAL RESUME:**
- **Upload Location:** `/profile/setup` (Onboarding) or `/profile` settings.
- **Backend API:** `POST /api/upload_resume`
- **Behavior:** The file is saved locally to `UPLOAD_DIR`. It is parsed, and the extracted ATS score, skills, and semantic structure are **saved permanently** to the user's `student_profiles` document in MongoDB.

**B. SPECIFIC/APPLICATION RESUME:**
- **Upload Location:** Workspace -> Opportunities -> Select "Specific Resume".
- **Backend API:** `POST /api/analyze_resume`
- **Behavior:** This is a **stateless endpoint**. It parses the uploaded file and returns the structured skills and ATS score to the frontend for on-the-fly job matching, but it **DOES NOT modify or replace** the student's General Resume in the database.

---

## 6. RESUME ANALYSIS

- **File Validation:** PDF, DOC, DOCX formats verified via `content_type`.
- **Parsing:** `pdfplumber` for PDFs, `python-docx` for Word documents.
- **Extraction:**
  - Basic text extraction using regex.
  - Skill extraction via predefined rules (`extract_skills_from_text`).
  - Canonical mapping via NLP `sentence_transformers` (`map_skills_bulk`).
- **Scoring:** The ATS score is calculated programmatically (`compute_ats_score`) based on document length, section presence, and keyword density.
- **AI Matching:** Uses local `sentence_transformers` to create vector embeddings of the student's skills vs. the job description to output a semantic fit score.

---

## 7. HOME PAGE

- **Purpose:** A high-level overview of career readiness.
- **Components:** Dynamic tabs (Overview, Skill Evidence, Practice, Plan, Recruiter View).
- **Data Sources:** Uses data from the authenticated `student_profile` (ATS score, Target Role).
- **Mock Data:** Many of the metrics in the Home tabs (like "7-Day Action Plan" tasks, exact ATS penalty modifiers, recruiter strengths) are dynamically generated via frontend rules/mock data based on the user's role, rather than deep backend analytics.

---

## 8. WORKSPACE

The Workspace is the core interactive dashboard (`/workspace`).

- **Overview:** 3-column dense UI showing Active Applications, Upcoming Rounds, and Placement Summary (Reads from frontend mock state).
- **Opportunities:** Displays real jobs from DB (`GET /api/jobs`). Allows checking Resume Fit using real backend Semantic AI (`POST /api/jobs/{id}/match`).
- **Applications:** HTML table displaying applied jobs and interview rounds.
- **Preparation & Progress:** UI components aggregating missing skills and application statuses.

---

## 9. COLLEGE JOB / OPPORTUNITY SYSTEM

- **Data Source:** Opportunities are stored in the MongoDB `job_profiles` and `companies` collections. (Pre-populated via `seed_data.py`).
- **Fields:** `title`, `company`, `required_skills`, `preferred_skills`, `experience_level`, `salary_range`, `location`, `description`.
- **Workflow:** Fetched via `GET /api/jobs`. Students click on an opportunity in the Workspace to view the Job Description (JD) and eligibility requirements.

---

## 10. APPLICATION MANAGEMENT

**NOT IMPLEMENTED IN BACKEND. (MOCK/DEMO ONLY)**

- The UI allows a user to select a resume and click "Submit Application".
- This updates a React state array (`setApplications`).
- **There is no `POST /api/applications` API.** If the user refreshes the page or logs out, all submitted applications disappear.

---

## 11. APPLICATION-SPECIFIC RESUME FIT

**FULLY IMPLEMENTED:**
- **Trigger:** User selects a Job and clicks "Check Resume Fit".
- **API:** `POST /api/jobs/{job_id}/match`
- **Logic:** The backend looks up the job's `required_skills`. It compares them against the student's skills (either passed from the general resume in DB or the statelessly uploaded specific resume).
- **Engine:** Uses `SentenceTransformers` (`app.services.semantic_matcher.py`) to generate embeddings and calculate cosine similarity to find missing/matching skills.

---

## 12. INTERVIEW / ROUND TRACKING

**NOT IMPLEMENTED IN BACKEND. (MOCK/DEMO ONLY)**

- Rounds (Online Assessment -> Tech 1 -> Tech 2 -> HR -> Offer) exist purely as string arrays in the `ApplicationsView.js` React component.
- The UI allows clicking status badges to move them from "pending" to "cleared", but this is not persisted to the database.

---

## 13. PREPARATION SYSTEM

**PARTIALLY IMPLEMENTED:**
- The frontend `PreparationView.js` calculates missing skills by looking at the mock applications array and generating a frequency map of missed requirements.
- The backend contains a RAG Assistant (`POST /api/assistant/chat`) that uses the Gemini API to provide interview answers and preparation guidance based on the user's resume context.

---

## 14. PROGRESS TRACKING

**MOCK/DEMO ONLY:**
- The `ProgressView.js` UI calculates progress bars (Resume Readiness, Application Success Rate) entirely based on the hardcoded/temporary React application state.

---

## 15. DATABASE

- **Technology:** MongoDB Atlas (NoSQL) accessed via Motor.
- **Collections:**
  - `users`: `_id`, `email`, `password` (hashed), `name`, `role`, `profile_setup_completed`.
  - `student_profiles`: `user_id` (foreign key to users), `full_name`, `resume` (complex object).
  - `user_sessions`: Refresh token storage.
  - `companies`: `_id`, `name`, `industry`, `description`.
  - `job_profiles`: `_id`, `title`, `company`, `required_skills`.
  - `analytics`: (Stores semantic match results temporarily).
  - `conversations`: Stores RAG AI chat history.

*Relationship Diagram:*
```text
users (1) --- (1) student_profiles
users (1) --- (M) user_sessions
users (1) --- (1) conversations
companies (1) --- (M) job_profiles
```

---

## 16. API DOCUMENTATION

**Authentication**
- `POST /api/auth/register`: Creates user. Body: `name, email, password`.
- `POST /api/auth/login`: Authenticates user. Returns access token, sets HttpOnly refresh cookie.
- `POST /api/auth/refresh`: Uses cookie to generate new access token.

**Resume & Profile**
- `POST /api/upload_resume`: Auth required. Uploads physical file, parses it, saves to `student_profiles`. (Returns 401 if missing JWT).
- `POST /api/analyze_resume`: Auth required. Uploads file, parses it, returns JSON **without** saving to DB.
- `DELETE /api/students/me`: Clears a student's resume data.

**Jobs & Matching**
- `GET /api/companies`: Returns all companies.
- `GET /api/jobs`: Returns all job opportunities.
- `POST /api/jobs/{job_id}/match`: Auth required. Body: `{"skills": [...]}`. Returns semantic similarity match score and missing skills.

**AI Assistant**
- `POST /api/assistant/chat`: Auth required. Sends message to Gemini LLM with resume context.
- `GET /api/assistant/history`: Auth required. Returns user chat history.

---

## 17. FRONTEND ROUTES

| Route | Component | Auth Required | Purpose |
|---|---|---|---|
| `/` | `Home` | Yes | Main career readiness dashboard |
| `/features` | `Features` | No | Public landing page (features) |
| `/login` | `Login` | No | Authentication |
| `/register` | `Register` | No | Account creation |
| `/profile/setup` | `Onboarding` | Yes | Initial data collection & resume upload |
| `/workspace` | `Workspace` | Yes | Core student management portal |
| `/profile` | `Profile` | Yes | Edit profile details |

---

## 18. FRONTEND COMPONENT STRUCTURE

- **`App.js`**: Core router. Uses wrappers like `<ProtectedRoute>` to block unauthenticated access.
- **`AuthContext.js`**: Global state provider. Manages `login`, `register`, `logout`, and token refresh logic via Axios interceptors.
- **`client.js`**: Axios instance configured with `baseURL` and interceptors for attaching the Bearer token.
- **`StudentDashboard.js`**: Massive parent component holding the layout for `/workspace`. Contains local React state for `applications`.
- **`UploadResume.js`**: Handles drag-and-drop file upload, loading animations, and POSTing to either `/upload_resume` or `/analyze_resume` depending on `mode` prop.

---

## 19. ADMIN / COLLEGE WORKFLOW

**NOT IMPLEMENTED.**
The backend contains seeded data for `companies` and `job_profiles`, but there is absolutely no frontend UI, API endpoint, or authentication role routing for Administrators to log in, create jobs, or view student applications.

---

## 20. SECURITY

**Strengths:**
- Secure password hashing (`passlib` + `bcrypt`).
- JWT authentication with Bearer tokens for API access.
- Separation of access tokens (localStorage) and refresh tokens (HttpOnly cookies).
- NoSQL Injection protection natively handled by Motor.
- CORS recently fixed to explicitly allow specific Vercel frontend origins dynamically.

**Current Security Issues:**
- Lack of rate limiting on `/api/auth/login` and `/api/upload_resume`.
- Missing file size limits on FastAPI `UploadFile` (could lead to memory exhaustion).

---

## 21. ERROR HANDLING

- **401 Unauthorized:** Axios response interceptor (`client.js`) automatically catches 401s, attempts to hit `/api/auth/refresh`, and retries the original request. If refresh fails, forcefully logs the user out.
- **400 Bad Request:** Thrown during `/register` if the email exists.
- **422 Unprocessable Entity:** Thrown natively by FastAPI if request payloads fail Pydantic validation.
- **File Validation:** Handled by throwing an explicit 400 if `content_type` is not PDF/DOC/DOCX.

---

## 22. ENVIRONMENT & CONFIGURATION

**Frontend (`.env`):**
- `REACT_APP_API_URL`: Points to the Render backend (e.g., `https://hireforge-fbxv.onrender.com/api`).

**Backend (`.env`):**
- `MONGO_URI`: MongoDB Atlas connection string.
- `JWT_SECRET_KEY`: String for signing tokens.
- `GEMINI_API_KEY`: For AI Assistant.

---

## 23. PROJECT STRUCTURE

```text
skill-gap-platform/
├── frontend/
│   ├── src/
│   │   ├── api/ (Axios client config)
│   │   ├── components/ (React UI components)
│   │   ├── context/ (AuthContext)
│   │   ├── pages/ (Top level route components)
├── backend/
│   ├── app/
│   │   ├── models/ (Pydantic schemas)
│   │   ├── routers/ (FastAPI endpoints)
│   │   ├── services/ (DB, NLP, Gemini LLM logic)
│   │   ├── dependencies.py (JWT auth logic)
│   │   ├── main.py (FastAPI entrypoint, CORS)
│   ├── uploaded_resumes/ (Local file storage)
```

---

## 24. COMPLETE DATA FLOW (Resume Match)

1. **Frontend:** User clicks "Check Resume Fit" in `OpportunitiesView`.
2. **API:** Axios sends `POST /api/jobs/{id}/match` with JWT Bearer token.
3. **Backend:** FastAPI routes to `semantic_job_match` in `learning.py`.
4. **Auth Validation:** `get_current_user` decodes JWT and validates user ID.
5. **Logic:** Fetches job required skills from DB. Uses `sentence_transformers` in `semantic_matcher.py` to compare against student's cached skills.
6. **Response:** Returns JSON with `match_score` and `missing_skills`.
7. **Frontend State:** `setMatchResult` saves the score.
8. **UI:** Big percentage number rendered on the screen.

---

## 25. ACTUAL VS INTENDED FUNCTIONALITY

| Feature | Intended Status | Actual Implementation Status |
|---|---|---|
| User Auth (Reg/Login) | Full | **IMPLEMENTED** (JWT + DB) |
| Resume Upload & Parsing | Full | **IMPLEMENTED** (PDF/DOCX extraction) |
| Job Board / Opportunities | Full | **IMPLEMENTED** (Reads from DB) |
| Resume Fit (Semantic AI) | Full | **IMPLEMENTED** (Sentence Transformers) |
| AI Chat Assistant | Full | **IMPLEMENTED** (Google Gemini Integration) |
| Application Submission | Full | **MOCK/DEMO DATA** (React State Only) |
| Interview Round Tracking | Full | **MOCK/DEMO DATA** (React State Only) |
| Admin Job Creation | Full | **NOT IMPLEMENTED** (Seeded DB data only) |

---

## 26. BUSINESS LOGIC

- **Stateless Specific Resumes:** Uploading a custom resume for a specific job *does not* overwrite the general resume on your profile. (Handled via separate `/api/analyze_resume` endpoint).
- **Data Isolation:** All dashboard queries are strictly scoped to the `current_user["id"]` decoded from the JWT token.

---

## 27. TESTING GUIDE

**TEST 1 — New Student Onboarding:**
1. Navigate to `/register`. Use a brand new email.
2. Verify redirect to `/profile/setup`.
3. Fill out college details and upload a PDF resume.
4. Verify extraction logic completes and redirects to `/workspace`.

**TEST 2 — Semantic Resume Fit:**
1. Open Workspace -> Opportunities tab.
2. Select any Job (e.g., Software Engineer).
3. Select "General Resume".
4. Click "Check Resume Fit".
5. Verify a percentage score and list of missing skills appears (proving the NLP backend is working).

**TEST 3 — Stateless Specific Resume:**
1. In Opportunities, select "Specific Resume".
2. Upload a drastically different resume (e.g., Marketing).
3. Check the fit score (it should be much lower).
4. Refresh the page and go to Home. Ensure your overall ATS score and General Resume remain unchanged.

---

## 28. KNOWN ISSUES

- **Issue:** Applications disappear on page refresh.
  - **Where:** `/workspace` (ApplicationsView.js).
  - **Why:** The "Apply" button only appends data to a local React `useState` array.
  - **Impact:** Students cannot permanently track their job applications.
  - **Fix Required:** Create a `POST /api/applications` backend endpoint and a new MongoDB `applications` collection.
- **Issue:** Admin portal missing.
  - **Why:** No frontend routes or backend APIs exist for creating companies/jobs.
  - **Fix Required:** Build an Admin React dashboard and protected role-based APIs.

---

## 29. FINAL PROJECT SUMMARY

Career Co-Pilot is a well-structured MVP with a robust architectural foundation. Its greatest strength lies in its **actual implementation of AI-driven semantic resume parsing and job matching**, through backend Python NLP models. Authentication, user profiling, and general data flows are implemented; their reliability and security should be assessed against tested behavior.

The primary limitation of the current codebase is that the "Application Management" and "Interview Tracking" features are strictly UI mockups. To evolve into a production-ready system, the backend must be expanded to include application state persistence and an Admin portal for job creation.

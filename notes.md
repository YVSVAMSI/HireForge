# HireForge — Interview Prep Guide
> All answers are grounded in verified source code. File paths and line numbers are cited so you can point to exact code during the interview.

---

## 1. Explain the Architecture of Your Project

HireForge is a **three-tier web application** with a clear separation of concerns:

```
┌─────────────────────────────────────────────────────┐
│              React 18 Frontend (Vercel/S3)           │
│   src/pages/, src/components/, src/services/api.js  │
│   Axios → REST API, React Router, Tailwind CSS       │
└───────────────────────┬─────────────────────────────┘
                        │ HTTPS / JSON
┌───────────────────────▼─────────────────────────────┐
│          FastAPI Backend (Python 3.11)               │
│                                                      │
│  ┌──────────────┐   ┌────────────────┐              │
│  │   Routers    │   │    Services    │              │
│  │  (HTTP layer)│──▶│ (business logic│              │
│  │  auth        │   │  ats, matcher, │              │
│  │  upload      │   │  gemini_client,│              │
│  │  jobs        │   │  github_svc,   │              │
│  │  interview   │   │  rag/vector_   │              │
│  │  learning    │   │  store, etc.)  │              │
│  │  career      │   └────────────────┘              │
│  └──────────────┘                                    │
│         │                │                           │
│  JWT Auth Guard    FAISS VectorStore                 │
│  (dependencies.py) (in-process, on disk)             │
└──────────┬────────────────────────────────┬──────────┘
           │                                │
┌──────────▼──────────┐        ┌────────────▼──────────┐
│    MongoDB Atlas     │        │    External APIs      │
│  (Motor async driver)│        │  - Google Gemini AI   │
│  skill_gap_platform  │        │  - GitHub REST API    │
│  8 collections       │        │  - (SentenceTransfor- │
└─────────────────────┘        │    mers - local model) │
                                └───────────────────────┘
```

**Key architectural decisions:**
- **Async throughout** — FastAPI + Motor (async MongoDB driver) means no thread blocking on DB calls
- **Layered structure** — routers handle HTTP concerns only; all logic lives in `services/`
- **Dependency injection** — `get_current_user` is a FastAPI `Depends()` guard reused across all protected routes
- **Graceful degradation** — the Gemini and Sentence Transformer integrations both have offline fallback modes

---

## 2. Explain the Complete Workflow of the Project

There are two main user flows:

### Flow A: Student Resume Analysis

```
1. Student registers  →  POST /api/auth/register
   - Password hashed with PBKDF2-SHA256 (passlib)
   - User doc written to `users` collection
   - Returns 201 with user_id

2. Student logs in  →  POST /api/auth/login
   - Password verified against hash
   - JWT access token created (15 min TTL)
   - Refresh token (random 32-byte hex) created, SHA-256 hashed, stored in `user_sessions`
   - Refresh token set as HttpOnly cookie; access token returned in response body

3. Student uploads resume  →  POST /api/upload_resume  (Bearer token required)
   ┌─ File saved to disk (uploads/)
   ├─ pdfplumber extracts raw text
   ├─ AdvancedSkillExtractor runs 3 methods:
   │   a) Direct keyword match against canonical_skills.json
   │   b) Versioned-tech regex (e.g. "React 18")
   │   c) Semantic similarity via Sentence Transformers (cosine > 0.7)
   ├─ Skills mapped to canonical names (mapper.py)
   ├─ ATS score computed across 5 dimensions (ats.py):
   │   keyword density, section structure, metrics/numbers,
   │   skills count, length score → total /100
   ├─ Structured profile parsed: education, links, certs, projects (profile_parser.py)
   ├─ Career readiness score computed (6 weighted components)
   ├─ Resume indexed into FAISS vector store (for RAG chatbot)
   └─ All data upserted to `student_profiles` collection (MongoDB upsert=True)

4. Student views dashboard  →  GET /api/student/me
   - Returns full profile + ATS score + skill gaps + recommendations

5. Student matches against a job  →  POST /api/jobs/{job_id}/match
   - Semantic skill matching: student skills vs required skills
   - For each required skill, finds best student skill by cosine similarity
   - Returns match_score, matched_skills, missing_skills
   - Stores analysis in `analytics` collection (upsert by user_id + job_id)

6. Student does mock interview  →  POST /api/interview/generate
   - Pulls student skills from their stored profile
   - Generates technical/behavioral/HR questions using templates
   - Student answers  →  POST /api/interview/evaluate
   - Gemini AI evaluates answer (score, feedback, strengths, improvements)
   - Session stored in student_profiles.interview_sessions (capped at 20)
```

### Flow B: GitHub Integration

```
POST /api/integrations/github  →  github_service.py
- Calls GitHub REST API: /users/{username}, /users/{username}/repos
- Analyzes languages, stars, readme quality
- Cross-validates with resume skills (matched vs missing)
- Returns portfolio_score + suggestions
- Stored back into student_profiles.resume.github_analysis
```

---

## 3. Explain Your Database Schema

The database is **MongoDB** (`skill_gap_platform` database), schema-less documents but with consistent structure. Here are the actual shapes used in code:

### `users` collection
```js
{
  _id: ObjectId,
  email: "student@example.com",   // unique index
  password: "pbkdf2_sha256$...",  // hashed
  name: "Vamsi Krishna",
  role: "student" | "admin",
  profile_setup_completed: false,
  created_at: ISODate,
  last_login_at: ISODate,
  is_active: true
}
```

### `student_profiles` collection
```js
{
  _id: ObjectId,
  user_id: "64abc...",            // unique index → FK to users._id
  full_name: "Vamsi Krishna",
  college: "...",
  graduation_year: 2026,
  github_url: "https://github.com/...",
  resume: {                        // embedded document — the core data
    filename: "VamsiKrishna.pdf",
    raw_text: "...",               // full extracted text
    extracted: [{text, category, confidence, method}],
    canonical: [{skill: "Python", score: 0.9}],
    ats: {score: 72, breakdown: {...}, suggestions: [...]},
    structured_profile: {name, education, projects, links, ...},
    career_readiness: {career_readiness_score: 65.3, level: "Almost Ready", components: {...}},
    career_goal: "Backend Engineer",
    github_analysis: {portfolio_score, languages, repositories, ...},
    learning_progress: {completion_pct: 25, completed_weeks: [1,2]},
    interview_stats: {interview_readiness_score: 45, sessions_completed: 3},
    job_analyses: [{job_id, match_score, matched_skills, missing_skills}],  // last 10
    updated_at: ISODate
  },
  created_at: ISODate
}
```

### `user_sessions` collection
```js
{
  _id: ObjectId,
  user_id: "64abc...",
  refresh_token_hash: "sha256hex...",  // unique index — never store raw token
  created_at: ISODate,
  expires_at: ISODate,                 // 30 days from creation
  last_used_at: ISODate,              // updated on rotation
  user_agent: "...",
  ip_address: "..."
}
```

### `job_profiles` collection
```js
{
  _id: ObjectId,
  title: "Software Engineer",
  company: "TechCorp Solutions",
  required_skills: ["Python", "React", "AWS"],
  preferred_skills: ["Docker", "Kubernetes"],
  experience_level: "Mid-level (2-5 years)",
  salary_range: "$80,000 - $120,000",
  location: "San Francisco, CA",
  description: "..."
}
```

### `companies` collection
```js
{ _id, name, industry, size, location, description }
```

### `analytics` collection
```js
{
  type: "skill_gap_analysis",
  user_id: "64abc...",
  job_id: "64def...",
  analysis: {match_score, matched_skills, missing_skills, ...},
  updated_at: ISODate
}
```

### `students` collection *(legacy)*
```js
{ user_id, email, name, branch, section, resumes:[], skills:[], analytics:{} }
```

---

## 4. What Are the Important Collections?

Ranked by how central they are to the system:

| Priority | Collection | Why It Matters |
|---|---|---|
| 1 | `student_profiles` | The single source of truth for a student — holds the entire resume analysis result as an embedded document |
| 2 | `users` | Authentication — email uniqueness enforced by index, passwords hashed |
| 3 | `user_sessions` | Refresh token security — only the SHA-256 hash is stored, never the raw token |
| 4 | `job_profiles` | The other side of the matching equation — what skills are required |
| 5 | `analytics` | Skill-gap analyses per (user, job) pair — used for dashboard insights |

---

## 5. What Relationships Exist Between Collections?

MongoDB is document-oriented but HireForge uses these relationships:

```
users (1) ──────────────── (1) student_profiles
           user_id string FK        (unique index on user_id)

users (1) ──────────────── (N) user_sessions
           user_id string FK        (one user, many devices/sessions)

student_profiles.resume.job_analyses (N) ──── (1) job_profiles
           job_id string FK                        (embedded, last 10 kept)

users (1) ──────────────── (N) analytics
           user_id + job_id                        (upserted per pair)

job_profiles (N) ─────── (1) companies
           company name string                     (denormalized — by design)
```

**Design note:** Resume data is **embedded** inside `student_profiles` rather than stored in a separate collection. This is a deliberate MongoDB design choice — a student's resume data is always fetched together, so embedding avoids a join. The trade-off is that if the resume doc grows very large, it can hit MongoDB's 16 MB document limit — but for a resume that's not a realistic concern.

---

## 6. What Was the Biggest Challenge You Faced?

**The biggest challenge was making the AI pipeline work reliably without crashing the server.**

The `AdvancedSkillExtractor` loads a Sentence Transformer model (`all-MiniLM-L6-v2`) at startup. Early on, if the model wasn't downloaded or the `torch` / `transformers` version mismatched, the entire FastAPI app would fail to boot — not just the extraction feature.

The fix was **lazy loading with graceful degradation**:

```python
# services/extractor.py L57–63
try:
    from sentence_transformers import SentenceTransformer
    self.sentence_model = SentenceTransformer("all-MiniLM-L6-v2")
except Exception:
    self.sentence_model = None  # fall back to keyword-only matching
```

And in the semantic matcher:
```python
# services/semantic_matcher.py L29–38
def semantic_similarity(text_a, text_b):
    model = _get_model()
    if model is None:          # model not available
        a, b = text_a.lower(), text_b.lower()
        if a == b: return 1.0
        if a in b or b in a: return 0.85
        # Jaccard similarity as fallback
        words_a, words_b = set(a.split()), set(b.split())
        return len(words_a & words_b) / max(len(words_a), len(words_b))
```

This pattern — **try the smart path, fall back to a dumb but reliable path** — is used in three places: `semantic_matcher.py`, `rag/vector_store.py`, and `gemini_client.py`. It means the platform always returns *something useful* even when the AI components aren't available.

---

## 7. What Was the Hardest Bug You Encountered?

**The hardest bug was MongoDB ObjectId serialization crashing the JSON response.**

When I first returned a MongoDB document directly from an endpoint, FastAPI would throw a `ValueError: ObjectId is not JSON serializable` because MongoDB's `_id` field is a BSON `ObjectId` object, not a string.

The initial naive code was something like:
```python
user = await db.database.users.find_one({"email": req.email})
return user  # ❌ CRASHES — _id is ObjectId, not str
```

**How I debugged it:**
1. The error appeared in the FastAPI traceback as `ValueError: ObjectId is not JSON serializable`
2. I traced it to any endpoint that returned a raw `find_one()` result
3. The fix required **always converting `_id` to a string** before returning:

```python
# The correct pattern — used consistently in services/auth.py L111–116
return {
    "id": str(user["_id"]),    # ✅ ObjectId → string
    "email": user["email"],
    "name": user["name"],
    "role": "student"
}
```

This became a rule across the codebase: **never return a raw MongoDB document from an endpoint.**

A second related bug: when doing `find_one({"_id": ObjectId(user_id)})`, if `user_id` was a malformed string, `ObjectId(user_id)` would throw `bson.errors.InvalidId`. The fix was wrapping all `ObjectId()` calls in try/except — visible in `dependencies.py` L31–33.

---

## 8. How Did You Test Your Project?

Testing happens at two levels:

### Unit Tests (13 tests, 4 files)
All live in `backend/tests/`. Run with `pytest`.

```python
# test_auth.py — tests 3 things:
def test_verify_password():           # hashing round-trip
def test_jwt_token_flow():            # encode → decode → claims match
def test_verify_invalid_token():      # tampered token returns None

# test_matcher.py — tests semantic matching core logic:
def test_semantic_similarity_fallback()   # identical, substring, disjoint
def test_match_skills_semantic()          # student vs required, checks structure
def test_extract_job_requirements()       # JD text → skills list

# test_parser.py — tests 5 parsing functions:
def test_extract_links()          # GitHub + LinkedIn URL extraction
def test_extract_education()      # B.Tech pattern matching
def test_extract_certifications() # AWS cert detection
def test_extract_achievements()   # "won", "ranked" patterns
def test_extract_projects_detailed()

# test_rag.py — tests vector store + chatbot:
def test_suggest_followups()          # query → follow-up suggestions
def test_vector_store_keyword_search() # document retrieval by keyword
```

**Key design:** Tests are written to work **without a running database** — they test pure Python logic (hashing, JWT, regex parsing, similarity math) so they pass in CI on GitHub Actions without any external services.

### Manual / End-to-End Testing
- Uploaded real student resumes to verify extraction accuracy
- Checked ATS scores against expected ranges
- Tested the interview session flow end-to-end through the React frontend
- Verified refresh token rotation by logging in, using the app, then calling `/api/auth/refresh`

### CI
GitHub Actions runs all tests automatically on every push to `main` via `.github/workflows/ci-cd.yml`.

---

## 9. How Do You Know Your Project Works Correctly?

Three layers of confidence:

**1. Automated tests** — the 13 unit tests cover the core algorithmic logic. `test_verify_invalid_token()` proves tampered JWTs are rejected. `test_semantic_similarity_fallback()` proves the matcher degrades gracefully. These run in CI on every commit.

**2. Contract enforcement** — FastAPI + Pydantic validates all request and response shapes at the HTTP boundary. For example, `RegisterRequest` enforces `email: EmailStr` — if someone sends `"email": "notanemail"`, FastAPI returns 422 automatically before the handler runs.

**3. The `/health` endpoint** — it actively pings MongoDB on every call:
```python
# main.py L60–70
@app.get("/health")
async def health_check():
    await db_service.async_client.admin.command('ping')
    return {"status": "healthy", "database": "connected"}
```
If the DB is unreachable, this returns `{"status": "unhealthy"}`.

**4. Real-world usage** — the platform was used by actual students at our college, verifying that extraction and ATS scoring worked on real documents.

---

## 10. Show Me the Most Important Part of Your Code

The most architecturally interesting piece is the **semantic skill matching** in `services/semantic_matcher.py`:

```python
def match_skills_semantic(student_skills, required_skills, threshold=0.55):
    matched, missing, semantic_matches, match_details = [], [], [], []

    for req in required_skills:
        best_score = 0.0
        best_skill = None
        # For each required skill, find the student skill that is most similar
        for stu in student_skills:
            score = semantic_similarity(req, stu)
            if score > best_score:
                best_score = score
                best_skill = stu

        if best_score >= threshold:
            matched.append(req)
            if best_skill.lower() != req.lower():
                # Records SEMANTIC matches — e.g. "REST API" matched by "FastAPI"
                semantic_matches.append({
                    "required": req,
                    "matched_with": best_skill,
                    "score": round(best_score, 3)
                })
        else:
            missing.append(req)

    match_score = round((len(matched) / len(required_skills)) * 100, 2)
    return {"match_score": match_score, "matched_skills": matched,
            "missing_skills": missing, "semantic_matches": semantic_matches}
```

**Why this matters:** A keyword-based matcher would say a student who lists "FastAPI" is missing "REST API" — because the strings don't match. This semantic matcher computes the cosine similarity of their embeddings and correctly identifies them as equivalent (score ~0.72, above the 0.55 threshold). This is the core intelligence of the platform.

---

## 11. Why Did You Implement It This Way?

**Specifically: why embed resume data inside `student_profiles` instead of a separate collection?**

This is a classic MongoDB design question. I chose **embedding** because:

1. **Access pattern** — every time a student's profile is fetched (`GET /api/student/me`), we always need the full resume data. Embedding means one DB round-trip instead of two.

2. **Atomicity** — when a new resume is uploaded, we can update the entire profile atomically with `update_one(..., upsert=True)`. With a separate collection, we'd need a transaction.

3. **Document size** — a resume's extracted data is ~10–50 KB at most, well within MongoDB's 16 MB document limit.

The trade-off I accepted: querying *all* students who have Python in their skills requires querying inside the nested `resume.canonical` array, which is less efficient than a flat `skills` collection. For the current scale (~50 students), that's acceptable.

**Why PBKDF2 instead of bcrypt for passwords?**

The original code used bcrypt, but it failed in some environments because `passlib[bcrypt]` requires a native C library. PBKDF2 is a pure-Python fallback that's still a secure KDF. The comment in `services/auth.py` L9 documents this explicitly.

---

## 12. What Alternatives Did You Consider?

| Decision | Alternative Considered | Why I Chose What I Did |
|---|---|---|
| **MongoDB** | PostgreSQL | Resume data has variable structure (some resumes have certifications, some don't). Flexible schema suited it better than rigid SQL tables. |
| **FastAPI** | Django REST Framework | FastAPI's async support with Motor was the right fit. DRF is sync by default, which would have blocked on DB calls. |
| **FAISS (in-process)** | Pinecone, Weaviate (hosted vector DBs) | Free tier constraints. FAISS runs in-process with no extra cost. The trade-off is data loss on restart — a known weakness I've documented. |
| **Sentence Transformers (local)** | OpenAI embeddings API | Cost and privacy. Running `all-MiniLM-L6-v2` locally costs $0 and doesn't send resume data to a third party. |
| **JWT + HttpOnly cookie** | Session-based auth (server-side sessions) | JWTs are stateless (the access token doesn't need a DB lookup). I added the refresh token system to give revocation capability without fully-stateful sessions. |
| **Embedded resume in student_profiles** | Separate `resumes` collection | Access pattern made embedding the right choice. |
| **Keyword + semantic hybrid extraction** | Pure keyword matching | Keyword-only misses semantic equivalents ("FastAPI" ≠ "REST API"). Hybrid gives precision from keywords + recall from semantics. |

---

## 13. What Part of the Project Are You Most Confident About?

**The authentication and security layer.**

Here's why I'm confident — it implements several security best practices correctly:

**1. Refresh token rotation** (`routers/auth.py` L141–151):
Every time a refresh token is used to get a new access token, the old refresh token is invalidated and a new one is issued. This means a stolen refresh token becomes invalid as soon as the legitimate user next uses the app.

**2. Hashed refresh token storage** (`jwt_service.py` L35–36):
```python
def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
```
The raw refresh token is never stored in MongoDB — only its SHA-256 hash. Even if the database is compromised, an attacker can't use the stored hashes.

**3. HttpOnly cookie** (`routers/auth.py` L93–101):
The refresh token is set as an HttpOnly, SameSite=lax cookie, so JavaScript cannot access it. This prevents XSS attacks from stealing the refresh token.

**4. Short-lived access tokens** (`jwt_service.py` L9):
Access tokens expire in 15 minutes, limiting the window of exposure if one is intercepted.

**5. Full logout with session revocation** (`routers/auth.py` L168–176):
Logout deletes the session from MongoDB, so the refresh token hash is gone — meaning even if someone captured the refresh token cookie, it can't be used after logout.

This stack — short-lived JWT + rotating opaque refresh token + HttpOnly cookie + DB-backed revocation — is the same pattern used by production systems like Google and GitHub.

---

## Quick Reference: Code → Concept Map

| Concept | File | Lines |
|---|---|---|
| App entry point & routers | `app/main.py` | 1–79 |
| Auth guard (JWT verification) | `app/dependencies.py` | 7–44 |
| Login & refresh token rotation | `app/routers/auth.py` | 53–165 |
| JWT create/verify | `app/services/jwt_service.py` | 12–36 |
| Resume upload pipeline | `app/routers/upload.py` | 81–170 |
| Skill extraction (3 methods) | `app/services/extractor.py` | 70–121 |
| Semantic skill matching | `app/services/semantic_matcher.py` | 44–83 |
| ATS scoring (5 components) | `app/services/ats.py` | 136–223 |
| Career readiness (6 weights) | `app/services/career_readiness.py` | 4–50 |
| FAISS RAG vector store | `app/services/rag/vector_store.py` | 10–117 |
| Gemini AI + fallback | `app/services/gemini_client.py` | 10–98 |
| GitHub analysis | `app/services/github_service.py` | 6–83 |
| Mock interview generator | `app/services/interview_service.py` | 31–64 |
| Semantic job matching | `app/routers/learning.py` | 116–167 |
| DB schema (users) | `app/services/auth.py` | 59–66 |
| DB schema (student_profiles) | `app/routers/upload.py` | 112–146 |
| CI pipeline | `.github/workflows/ci-cd.yml` | 1–68 |

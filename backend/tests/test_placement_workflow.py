import io
from copy import deepcopy
from datetime import datetime
from typing import Any, Dict, List, Optional

import docx
import httpx
import pytest
from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from app.main import app
from app.services import database as db_module
from app.services.eligibility import evaluate_student_eligibility
from app.services.jwt_service import jwt_service
from app.services.notification import dispatch_job_notifications
from app.routers import admin as admin_router
from app.routers import applications as applications_router
from app.routers import auth as auth_router
from app.routers import career as career_router
from app.routers import integrations as integrations_router
from app.routers import jobs as jobs_router
from app.routers import learning as learning_router
from app.routers import notifications as notifications_router
from app.routers import preparation as preparation_router
from app.routers import upload as upload_router
from app.services import auth as auth_service
from app.services.rag import assistant as assistant_service
from app import dependencies as deps_module


class _InsertOneResult:
    def __init__(self, inserted_id):
        self.inserted_id = inserted_id


class _UpdateResult:
    def __init__(self, matched_count: int, modified_count: int):
        self.matched_count = matched_count
        self.modified_count = modified_count


class _DeleteResult:
    def __init__(self, deleted_count: int):
        self.deleted_count = deleted_count


def _match_filter(doc: Dict[str, Any], filt: Optional[Dict[str, Any]]) -> bool:
    if not filt:
        return True
    for k, v in filt.items():
        if doc.get(k) != v:
            return False
    return True


class FakeAsyncCursor:
    def __init__(self, docs: List[Dict[str, Any]]):
        self._docs = list(docs)
        self._idx = 0

    def sort(self, key: str, direction: int):
        reverse = direction == -1
        self._docs.sort(
            key=lambda d: (d.get(key) is not None, d.get(key) or datetime.min),
            reverse=reverse,
        )
        return self

    def __aiter__(self):
        self._idx = 0
        return self

    async def __anext__(self):
        if self._idx >= len(self._docs):
            raise StopAsyncIteration
        item = deepcopy(self._docs[self._idx])
        self._idx += 1
        return item


def _apply_projection(doc: Dict[str, Any], projection: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    out = deepcopy(doc)
    if not projection:
        return out
    for k, v in projection.items():
        if v == 0:
            out.pop(k, None)
    return out


class FakeAsyncCollection:
    def __init__(self, unique_compound: Optional[List[str]] = None):
        self.docs: List[Dict[str, Any]] = []
        self.unique_compound = unique_compound

    async def find_one(self, filt: Optional[Dict[str, Any]] = None, projection: Optional[Dict[str, Any]] = None):
        for doc in self.docs:
            if _match_filter(doc, filt):
                return _apply_projection(doc, projection)
        return None

    def find(self, filt: Optional[Dict[str, Any]] = None, projection: Optional[Dict[str, Any]] = None):
        matched = [_apply_projection(d, projection) for d in self.docs if _match_filter(d, filt)]
        return FakeAsyncCursor(matched)

    async def insert_one(self, doc: Dict[str, Any]):
        new_doc = deepcopy(doc)
        if "_id" not in new_doc:
            new_doc["_id"] = ObjectId()
        if self.unique_compound:
            for existing in self.docs:
                if all(existing.get(k) == new_doc.get(k) for k in self.unique_compound):
                    raise DuplicateKeyError("Duplicate key error")
        self.docs.append(new_doc)
        return _InsertOneResult(new_doc["_id"])

    async def update_one(self, filt: Dict[str, Any], update: Dict[str, Any], upsert: bool = False):
        for idx, doc in enumerate(self.docs):
            if _match_filter(doc, filt):
                if "$set" in update:
                    for k, v in update["$set"].items():
                        doc[k] = deepcopy(v)
                if "$push" in update:
                    for k, v in update["$push"].items():
                        doc.setdefault(k, []).append(deepcopy(v))
                if "$unset" in update:
                    for k in update["$unset"]:
                        doc.pop(k, None)
                self.docs[idx] = doc
                return _UpdateResult(1, 1)

        if upsert:
            new_doc = deepcopy(filt)
            if "$setOnInsert" in update:
                for k, v in update["$setOnInsert"].items():
                    new_doc[k] = deepcopy(v)
            if "$set" in update:
                for k, v in update["$set"].items():
                    new_doc[k] = deepcopy(v)
            if "$push" in update:
                for k, v in update["$push"].items():
                    new_doc.setdefault(k, []).append(deepcopy(v))
            if "_id" not in new_doc:
                new_doc["_id"] = ObjectId()
            self.docs.append(new_doc)
            return _UpdateResult(0, 1)

        return _UpdateResult(0, 0)

    async def delete_one(self, filt: Dict[str, Any]):
        for idx, doc in enumerate(self.docs):
            if _match_filter(doc, filt):
                self.docs.pop(idx)
                return _DeleteResult(1)
        return _DeleteResult(0)

    async def delete_many(self, filt: Dict[str, Any]):
        before = len(self.docs)
        self.docs = [d for d in self.docs if not _match_filter(d, filt)]
        return _DeleteResult(before - len(self.docs))

    async def count_documents(self, filt: Optional[Dict[str, Any]] = None) -> int:
        return sum(1 for d in self.docs if _match_filter(d, filt))


class FakeDatabase:
    def __init__(self):
        self.users = FakeAsyncCollection()
        self.student_profiles = FakeAsyncCollection()
        self.job_profiles = FakeAsyncCollection()
        self.notifications = FakeAsyncCollection()
        self.applications = FakeAsyncCollection(unique_compound=["user_id", "job_id"])
        self.analytics = FakeAsyncCollection()
        self.companies = FakeAsyncCollection()
        self.user_sessions = FakeAsyncCollection()
        self.conversations = FakeAsyncCollection()
        self.preparation_progress = FakeAsyncCollection()
        self.preparation_chats = FakeAsyncCollection()


class FakeDatabaseService:
    def __init__(self):
        self.database = FakeDatabase()


@pytest.fixture
def fake_db(monkeypatch, tmp_path):
    service = FakeDatabaseService()

    async def _get_db():
        return service

    monkeypatch.setattr(upload_router, "UPLOAD_DIR", str(tmp_path))
    monkeypatch.setattr(admin_router, "UPLOAD_DIR", str(tmp_path))
    monkeypatch.setattr(db_module.db_service, "database", service.database)

    for mod in (
        db_module,
        deps_module,
        admin_router,
        applications_router,
        auth_router,
        career_router,
        integrations_router,
        jobs_router,
        learning_router,
        notifications_router,
        preparation_router,
        upload_router,
        auth_service,
        assistant_service,
    ):
        if hasattr(mod, "get_database"):
            monkeypatch.setattr(mod, "get_database", _get_db)

    return service


def _make_docx_bytes(text: str) -> bytes:
    document = docx.Document()
    for line in text.split("\n"):
        document.add_paragraph(line)
    buf = io.BytesIO()
    document.save(buf)
    return buf.getvalue()


def _auth_header(user_doc: Dict[str, Any]) -> Dict[str, str]:
    token = jwt_service.create_access_token(
        {"sub": str(user_doc["_id"]), "role": user_doc.get("role", "student")}
    )
    return {"Authorization": f"Bearer {token}"}


# ---------------------------------------------------------------------------
# 1. Unit tests for eligibility evaluation service
# ---------------------------------------------------------------------------

def test_eligibility_passes_and_rejects_with_specific_reasons():
    drive = {
        "title": "SDE-1",
        "company": "Acme Corp",
        "eligibility_criteria": {
            "min_cgpa": 9.0,
            "min_tenth_pct": 60.0,
            "min_twelfth_pct": 85.0,
            "allowed_branches": ["CSE", "ISE"],
            "max_backlogs": 0,
        },
    }

    qualifying_student = {
        "cgpa": 9.2,
        "tenth_pct": 88.0,
        "twelfth_pct": 91.0,
        "branch": "cse",
        "active_backlogs": 0,
    }
    res_pass = evaluate_student_eligibility(qualifying_student, drive)
    assert res_pass["eligible"] is True
    assert res_pass["reasons"] == []

    fail_cgpa = {**qualifying_student, "cgpa": 8.4}
    res_cgpa = evaluate_student_eligibility(fail_cgpa, drive)
    assert res_cgpa["eligible"] is False
    assert any("CGPA" in r for r in res_cgpa["reasons"])

    fail_tenth = {**qualifying_student, "tenth_pct": 58.0}
    res_tenth = evaluate_student_eligibility(fail_tenth, drive)
    assert res_tenth["eligible"] is False
    assert any("10th" in r for r in res_tenth["reasons"])

    fail_twelfth = {**qualifying_student, "twelfth_pct": 80.0}
    res_twelfth = evaluate_student_eligibility(fail_twelfth, drive)
    assert res_twelfth["eligible"] is False
    assert any("12th" in r for r in res_twelfth["reasons"])

    missing_profile = {}
    res_missing = evaluate_student_eligibility(missing_profile, drive)
    assert res_missing["eligible"] is False
    assert "Academic profile incomplete: CGPA required" in res_missing["reasons"]
    assert "Academic profile incomplete: 10th percentage required" in res_missing["reasons"]
    assert "Academic profile incomplete: 12th percentage required" in res_missing["reasons"]
    assert "Academic profile incomplete: Branch required" in res_missing["reasons"]


# ---------------------------------------------------------------------------
# 2. Targeted notifications (eligible only)
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_dispatch_job_notifications_targets_only_eligible_students(fake_db):
    eligible_uid = str(ObjectId())
    ineligible_uid = str(ObjectId())

    await fake_db.database.student_profiles.insert_one({
        "user_id": eligible_uid,
        "cgpa": 9.1,
        "tenth_pct": 85.0,
        "twelfth_pct": 90.0,
        "branch": "CSE",
        "active_backlogs": 0,
    })
    await fake_db.database.student_profiles.insert_one({
        "user_id": ineligible_uid,
        "cgpa": 7.4,
        "tenth_pct": 85.0,
        "twelfth_pct": 90.0,
        "branch": "CSE",
        "active_backlogs": 0,
    })

    job_doc = {
        "_id": ObjectId(),
        "company": "Vertex AI",
        "title": "ML Engineer",
        "deadline": "2026-10-01",
        "eligibility_criteria": {
            "min_cgpa": 8.5,
            "min_tenth_pct": 60.0,
            "min_twelfth_pct": 85.0,
        },
    }

    notified = await dispatch_job_notifications(fake_db, job_doc)
    assert notified == 1

    eligible_notifs = [n for n in fake_db.database.notifications.docs if n["user_id"] == eligible_uid]
    ineligible_notifs = [n for n in fake_db.database.notifications.docs if n["user_id"] == ineligible_uid]

    assert len(eligible_notifs) == 1
    assert eligible_notifs[0]["type"] == "new_eligible_drive"
    assert eligible_notifs[0]["read"] is False
    assert len(ineligible_notifs) == 0


# ---------------------------------------------------------------------------
# 3. Tailored resume analysis with job_id (stateless w.r.t. student_profiles.resume)
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_tailored_analyze_resume_with_job_id_does_not_overwrite_profile(fake_db):
    student_id = ObjectId()
    student_user = {
        "_id": student_id,
        "email": "student1@college.edu",
        "name": "Alice",
        "role": "student",
        "profile_setup_completed": True,
    }
    fake_db.database.users.docs.append(student_user)

    original_resume = {
        "filename": "general_resume.pdf",
        "ats": {"score": 72},
        "canonical": [{"skill": "Python"}],
    }
    fake_db.database.student_profiles.docs.append({
        "user_id": str(student_id),
        "cgpa": 9.1,
        "tenth_pct": 85.0,
        "twelfth_pct": 90.0,
        "branch": "CSE",
        "active_backlogs": 0,
        "resume": deepcopy(original_resume),
    })

    job_id = ObjectId()
    fake_db.database.job_profiles.docs.append({
        "_id": job_id,
        "title": "Backend Engineer",
        "company": "CloudScale",
        "required_skills": ["Python", "Docker", "SQL"],
        "eligibility_criteria": {"min_cgpa": 8.0},
    })

    docx_bytes = _make_docx_bytes(
        "Alice\nSoftware Engineer\nExperience\nBuilt scalable APIs in Python, SQL, and Docker.\n"
        "Education\nB.Tech CSE\nProjects\nCloudScale microservice deployment."
    )

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/analyze_resume",
            headers=_auth_header(student_user),
            data={"job_id": str(job_id)},
            files={
                "file": (
                    "tailored_cloudscale.docx",
                    docx_bytes,
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
        )
    assert resp.status_code == 200
    body = resp.json()
    assert "ats" in body and isinstance(body["ats"]["score"], (int, float))
    assert body["job_match"] is not None
    assert body["job_match"]["job_id"] == str(job_id)
    assert "match_score" in body["job_match"]
    assert "Python" in body["job_match"]["matched_skills"]

    # Stored general resume must remain untouched
    stored_profile = fake_db.database.student_profiles.docs[0]
    assert stored_profile["resume"] == original_resume


# ---------------------------------------------------------------------------
# 4. Applications API (403 ineligible, 409 duplicate, initial rounds persisted)
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_applications_eligibility_gate_duplicate_check_and_rounds(fake_db):
    elig_user = {
        "_id": ObjectId(),
        "email": "qual@college.edu",
        "name": "Qualifying Student",
        "role": "student",
    }
    inelig_user = {
        "_id": ObjectId(),
        "email": "low@college.edu",
        "name": "Ineligible Student",
        "role": "student",
    }
    fake_db.database.users.docs.extend([elig_user, inelig_user])

    fake_db.database.student_profiles.docs.extend([
        {
            "user_id": str(elig_user["_id"]),
            "cgpa": 9.3,
            "tenth_pct": 88.0,
            "twelfth_pct": 92.0,
            "branch": "CSE",
            "active_backlogs": 0,
            "resume": {
                "ats": {"score": 84},
                "canonical": [{"skill": "Python"}, {"skill": "SQL"}],
            },
        },
        {
            "user_id": str(inelig_user["_id"]),
            "cgpa": 7.0,
            "tenth_pct": 55.0,
            "twelfth_pct": 70.0,
            "branch": "MECH",
            "active_backlogs": 1,
            "resume": {"ats": {"score": 70}, "canonical": [{"skill": "Python"}]},
        },
    ])

    job_id = ObjectId()
    fake_db.database.job_profiles.docs.append({
        "_id": job_id,
        "title": "Platform Engineer",
        "company": "StripeX",
        "required_skills": ["Python", "SQL", "Docker"],
        "eligibility_criteria": {
            "min_cgpa": 9.0,
            "min_tenth_pct": 60.0,
            "min_twelfth_pct": 85.0,
            "allowed_branches": ["CSE", "ISE"],
            "max_backlogs": 0,
        },
    })

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # Ineligible student blocked with 403
        resp_403 = await client.post(
            "/api/applications",
            headers=_auth_header(inelig_user),
            json={"job_id": str(job_id), "resume_mode": "general"},
        )
        assert resp_403.status_code == 403
        assert len(resp_403.json()["detail"]["reasons"]) >= 3

        # Eligible student succeeds
        resp_200 = await client.post(
            "/api/applications",
            headers=_auth_header(elig_user),
            json={"job_id": str(job_id), "resume_mode": "general"},
        )
        assert resp_200.status_code == 200
        app_data = resp_200.json()
        assert app_data["current_round"] == "Online Assessment"
        assert app_data["status"] == "In Progress"
        assert app_data["rounds"][0] == {"name": "Applied", "status": "cleared"}
        assert app_data["rounds"][1] == {"name": "Online Assessment", "status": "pending"}

        # Duplicate application blocked with 409
        resp_409 = await client.post(
            "/api/applications",
            headers=_auth_header(elig_user),
            json={"job_id": str(job_id), "resume_mode": "general"},
        )
        assert resp_409.status_code == 409

        # GET /api/applications/me returns persisted application
        me_resp = await client.get("/api/applications/me", headers=_auth_header(elig_user))
        assert me_resp.status_code == 200
        assert len(me_resp.json()) == 1
        assert me_resp.json()[0]["company"] == "StripeX"


# ---------------------------------------------------------------------------
# 5. Admin RBAC, drive creation notifications & stage progression
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_admin_rbac_and_round_progression_notifications(fake_db):
    admin_user = {
        "_id": ObjectId(),
        "email": "admin@college.edu",
        "name": "Placement Admin",
        "role": "admin",
    }
    student_a = {
        "_id": ObjectId(),
        "email": "top@college.edu",
        "name": "Top Student",
        "role": "student",
    }
    student_b = {
        "_id": ObjectId(),
        "email": "other@college.edu",
        "name": "Other Student",
        "role": "student",
    }
    fake_db.database.users.docs.extend([admin_user, student_a, student_b])

    fake_db.database.student_profiles.docs.extend([
        {
            "user_id": str(student_a["_id"]),
            "full_name": "Top Student",
            "cgpa": 9.5,
            "tenth_pct": 92.0,
            "twelfth_pct": 94.0,
            "branch": "CSE",
            "active_backlogs": 0,
            "resume": {
                "ats": {"score": 88},
                "canonical": [{"skill": "Python"}, {"skill": "React"}],
            },
        },
        {
            "user_id": str(student_b["_id"]),
            "full_name": "Other Student",
            "cgpa": 6.5,
            "tenth_pct": 70.0,
            "twelfth_pct": 72.0,
            "branch": "CSE",
            "active_backlogs": 0,
        },
    ])

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # Student gets 403 on admin endpoints
        res_get = await client.get("/api/admin/jobs", headers=_auth_header(student_a))
        assert res_get.status_code == 403
        res_post = await client.post(
            "/api/admin/jobs",
            headers=_auth_header(student_a),
            json={"title": "SDE", "company": "X"},
        )
        assert res_post.status_code == 403

        # Admin publishes drive -> only student_a notified
        drive_res = await client.post(
            "/api/admin/jobs",
            headers=_auth_header(admin_user),
            json={
                "title": "Full Stack Intern",
                "company": "NovaTech",
                "location": "Remote",
                "required_skills": ["Python", "React"],
                "eligibility_criteria": {
                    "min_cgpa": 9.0,
                    "min_tenth_pct": 60.0,
                    "min_twelfth_pct": 85.0,
                },
            },
        )
        assert drive_res.status_code == 200
        drive_body = drive_res.json()
        assert drive_body["notified_count"] == 1
        assert drive_body["eligible_student_count"] == 1
        drive_id = drive_body["id"]

        # Student A checks notifications (1 unread) and feed (eligible=True); Student B has 0 notifications and eligible=False
        notif_a = (await client.get("/api/notifications", headers=_auth_header(student_a))).json()
        assert notif_a["unread_count"] == 1
        notif_b = (await client.get("/api/notifications", headers=_auth_header(student_b))).json()
        assert notif_b["unread_count"] == 0

        feed_b = (await client.get("/api/jobs/feed", headers=_auth_header(student_b))).json()
        assert feed_b[0]["eligibility"]["eligible"] is False

        # Student A applies
        app_res = await client.post(
            "/api/applications",
            headers=_auth_header(student_a),
            json={"job_id": drive_id, "resume_mode": "general"},
        )
        assert app_res.status_code == 200
        app_id = app_res.json()["id"]

        # Admin sees applicant in /api/admin/jobs/{job_id}/applicants
        applicants_res = await client.get(
            f"/api/admin/jobs/{drive_id}/applicants",
            headers=_auth_header(admin_user),
        )
        assert applicants_res.status_code == 200
        assert len(applicants_res.json()) == 1
        assert applicants_res.json()[0]["cgpa"] == 9.5

        # Admin clears Online Assessment -> advances to Technical Round 1
        pass_res = await client.patch(
            f"/api/admin/applications/{app_id}/stage",
            headers=_auth_header(admin_user),
            json={"action": "cleared", "feedback": "Strong coding score"},
        )
        assert pass_res.status_code == 200
        assert pass_res.json()["current_round"] == "Technical Round 1"
        assert pass_res.json()["status"] == "In Progress"

        # Admin rejects on Technical Round 1
        rej_res = await client.patch(
            f"/api/admin/applications/{app_id}/stage",
            headers=_auth_header(admin_user),
            json={"action": "rejected", "feedback": "Needs deeper system design prep"},
        )
        assert rej_res.status_code == 200
        assert rej_res.json()["status"] == "Rejected"
        assert rej_res.json()["rejected_round"] == "Technical Round 1"
        assert rej_res.json()["feedback"] == "Needs deeper system design prep"

        # Student A now has 3 unread notifications (1 new_eligible_drive + 2 round_update)
        notifs_after = (await client.get("/api/notifications", headers=_auth_header(student_a))).json()
        assert notifs_after["unread_count"] == 3
        round_updates = [n for n in notifs_after["notifications"] if n["type"] == "round_update"]
        assert len(round_updates) == 2

        # Mark one notification as read
        first_notif_id = notifs_after["notifications"][0]["id"]
        mark_res = await client.patch(
            f"/api/notifications/{first_notif_id}/read",
            headers=_auth_header(student_a),
        )
        assert mark_res.status_code == 200

        # Dashboard notifications_count reflects 2 unread
        dash_res = await client.get("/api/dashboard", headers=_auth_header(student_a))
        assert dash_res.status_code == 200
        assert dash_res.json()["notifications_count"] == 2


@pytest.mark.asyncio
async def test_custom_rounds_jd_delivery_google_ats_and_role_isolation(fake_db):
    admin_user = {
        "_id": ObjectId(),
        "email": "admin@college.edu",
        "name": "Placement Admin",
        "role": "admin",
    }
    student_user = {
        "_id": ObjectId(),
        "email": "xyz@college.edu",
        "name": "XYZ Student",
        "role": "student",
    }
    fake_db.database.users.docs.extend([admin_user, student_user])
    fake_db.database.student_profiles.docs.append({
        "user_id": str(student_user["_id"]),
        "cgpa": 9.4,
        "tenth_pct": 90.0,
        "twelfth_pct": 92.0,
        "branch": "CSE",
        "active_backlogs": 0,
    })

    jd_bytes = _make_docx_bytes(
        "Google SWE Job Description\n"
        "Required: Python, Go, Distributed Systems, Kubernetes, SQL.\n"
        "Responsibilities: Design low-latency microservices and optimize p99 latency."
    )

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # Admin cannot access or mutate student profile/applications
        assert (await client.get("/api/student/me", headers=_auth_header(admin_user))).status_code == 403
        assert (
            await client.post(
                "/api/student/profile",
                headers=_auth_header(admin_user),
                json={"college": "Dayananda", "cgpa": 9.1},
            )
        ).status_code == 403

        # Admin uploads JD file + custom selection process rounds
        create_res = await client.post(
            "/api/admin/jobs",
            headers=_auth_header(admin_user),
            data={
                "company": "Google",
                "title": "SWE University Grad",
                "location": "Bengaluru",
                "required_skills": "Python, Go, Kubernetes, SQL",
                "rounds": '["Coding Screen", "System Design", "Googleyness"]',
                "min_cgpa": "8.5",
            },
            files={
                "file": (
                    "Google_SWE_JD.docx",
                    jd_bytes,
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
        )
        assert create_res.status_code == 200
        job_data = create_res.json()
        assert job_data["rounds"] == ["Applied", "Coding Screen", "System Design", "Googleyness", "Offer"]
        assert job_data["jd_filename"] == "Google_SWE_JD.docx"
        assert job_data["has_jd_file"] is True
        assert "Distributed Systems" in job_data["jd_text"]
        job_id = job_data["id"]

        # Student sees custom rounds & JD metadata in /api/jobs/feed and can download JD
        feed_res = await client.get("/api/jobs/feed", headers=_auth_header(student_user))
        assert feed_res.status_code == 200
        assert feed_res.json()[0]["rounds"] == ["Applied", "Coding Screen", "System Design", "Googleyness", "Offer"]
        assert feed_res.json()[0]["jd_filename"] == "Google_SWE_JD.docx"

        jd_dl = await client.get(f"/api/jobs/{job_id}/jd", headers=_auth_header(student_user))
        assert jd_dl.status_code == 200
        assert len(jd_dl.content) > 0

        # Tailored resume evaluated with Google-style JD ATS scoring
        strong_resume = _make_docx_bytes(
            "XYZ Student\nxyz@college.edu | 555-123-4567 | github.com/xyz\n"
            "Experience\n"
            "• Engineered distributed microservices in Python and Go on Kubernetes, reducing p99 latency by 42% across 2M requests/day.\n"
            "• Optimized PostgreSQL and SQL query pipelines, cutting database costs by 30% for 50k users.\n"
            "Projects\n"
            "• Built Kubernetes autoscaler in Go handling 10k rps.\n"
            "Education\nB.Tech CSE\nSkills\nPython, Go, Kubernetes, SQL"
        )
        ats_res = await client.post(
            "/api/analyze_resume",
            headers=_auth_header(student_user),
            data={"job_id": job_id},
            files={
                "file": (
                    "google_tailored.docx",
                    strong_resume,
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
        )
        assert ats_res.status_code == 200
        ats_body = ats_res.json()["ats"]
        assert ats_body["mode"] == "jd_evaluated"
        assert ats_body["xyz_bullets_count"] >= 2
        assert ats_body["breakdown"]["required_skills_score"] > 0
        assert ats_body["score"] >= 60

        # Refresh endpoint rejects cross-user session swap via X-Expected-User-Id
        refresh_token = "cross_tab_test_token"
        await fake_db.database.user_sessions.insert_one({
            "user_id": str(admin_user["_id"]),
            "refresh_token_hash": jwt_service.hash_refresh_token(refresh_token),
            "expires_at": datetime(2099, 1, 1),
        })
        client.cookies.set("refresh_token", refresh_token)
        mismatch_res = await client.post(
            "/api/auth/refresh",
            headers={"X-Expected-User-Id": str(student_user["_id"])},
        )
        assert mismatch_res.status_code == 401


@pytest.mark.asyncio
async def test_unrelated_nptel_certificate_scores_low_and_jd_persists_in_db(fake_db):
    import os

    admin_user = {
        "_id": ObjectId(),
        "email": "admin@college.edu",
        "name": "Placement Admin",
        "role": "admin",
    }
    student_user = {
        "_id": ObjectId(),
        "email": "stu@college.edu",
        "name": "Jane Doe",
        "role": "student",
    }
    fake_db.database.users.docs.extend([admin_user, student_user])
    fake_db.database.student_profiles.docs.append({
        "user_id": str(student_user["_id"]),
        "cgpa": 9.3,
        "tenth_pct": 90.0,
        "twelfth_pct": 92.0,
        "branch": "CSE",
        "active_backlogs": 0,
    })

    # Simulate an NPTEL certificate uploaded as JD (non-job certificate text, zero required skills)
    nptel_bytes = _make_docx_bytes(
        "NPTEL Online Certification\n"
        "This certificate is awarded to Jane Doe for completing Elite Gold in Joy of Computing.\n"
        "Roll No: NPTEL24CS10234 | Consolidated Score: 88% | IIT Ropar"
    )
    swe_resume = _make_docx_bytes(
        "Jane Doe\njane@college.edu | 555-123-4567\n"
        "Experience\n"
        "• Engineered microservices in Python, React, Docker, and PostgreSQL, reducing p99 latency by 45% across 1M requests.\n"
        "• Built CI/CD pipelines on AWS, cutting deployment time by 60%.\n"
        "Projects\n"
        "• Distributed Task Queue using FastAPI and Redis.\n"
        "Education\nB.Tech CSE\nSkills\nPython, React, Docker, PostgreSQL, AWS"
    )

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        create_res = await client.post(
            "/api/admin/jobs",
            headers=_auth_header(admin_user),
            data={
                "company": "CertTest Corp",
                "title": "Software Engineer",
                "rounds": '["OA", "Technical Interview"]',
            },
            files={
                "file": (
                    "nptel_cert.docx",
                    nptel_bytes,
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
        )
        assert create_res.status_code == 200
        job_id = create_res.json()["id"]

        # Simulate Render ephemeral disk wipe: remove local jd_filepath on disk
        stored_job = fake_db.database.job_profiles.docs[-1]
        if stored_job.get("jd_filepath") and os.path.exists(stored_job["jd_filepath"]):
            os.remove(stored_job["jd_filepath"])

        # Student can STILL view/download the JD file directly from MongoDB jd_file_b64
        jd_dl = await client.get(f"/api/jobs/{job_id}/jd", headers=_auth_header(student_user))
        assert jd_dl.status_code == 200
        assert jd_dl.content == nptel_bytes

        # Resume against NPTEL certificate must NOT score 87/100 or 100% match
        ats_res = await client.post(
            "/api/analyze_resume",
            headers=_auth_header(student_user),
            data={"job_id": job_id},
            files={
                "file": (
                    "swe_resume.docx",
                    swe_resume,
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
        )
        assert ats_res.status_code == 200
        body = ats_res.json()
        assert body["ats"]["mode"] == "jd_evaluated"
        assert body["ats"]["score"] < 25
        assert body["job_match"]["match_score"] < 25

        # Unreadable/empty JD (e.g. scanned image PDF with no description & no skills) -> 0 score, 0% match
        empty_job_id = ObjectId()
        await fake_db.database.job_profiles.insert_one({
            "_id": empty_job_id,
            "title": "Image PDF Drive",
            "company": "ScanCorp",
            "description": "",
            "jd_text": "",
            "required_skills": [],
            "jd_filename": "scanned_cert.pdf",
            "jd_file_b64": "JVBERi0xLjQK",
        })
        unreadable_res = await client.post(
            "/api/analyze_resume",
            headers=_auth_header(student_user),
            data={"job_id": str(empty_job_id)},
            files={
                "file": (
                    "swe_resume.docx",
                    swe_resume,
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
        )
        assert unreadable_res.status_code == 200
        ubody = unreadable_res.json()
        assert ubody["ats"]["mode"] == "jd_unreadable"
        assert ubody["ats"]["score"] == 0
        assert ubody["job_match"]["match_score"] == 0.0


@pytest.mark.asyncio
async def test_gemini_preparation_workspace_and_removed_endpoints(fake_db, monkeypatch):
    from app.services import gemini_client

    student_user = {
        "_id": ObjectId(),
        "email": "prep@college.edu",
        "name": "Prep Student",
        "role": "student",
    }
    inelig_user = {
        "_id": ObjectId(),
        "email": "lowprep@college.edu",
        "name": "Low CGPA Student",
        "role": "student",
    }
    fake_db.database.users.docs.extend([student_user, inelig_user])
    fake_db.database.student_profiles.docs.extend([
        {
            "user_id": str(student_user["_id"]),
            "branch": "CSE",
            "cgpa": 9.1,
            "tenth_pct": 88.0,
            "twelfth_pct": 90.0,
            "active_backlogs": 0,
            "resume": {
                "raw_text": "Prep Student\nExperience\nBuilt FastAPI APIs with Python and SQL.\nProjects\nTask Manager.",
                "ats": {"score": 82},
                "canonical": [{"skill": "Python"}, {"skill": "SQL"}],
                "structured_profile": {"skills": ["Python", "SQL"]},
            },
        },
        {
            "user_id": str(inelig_user["_id"]),
            "branch": "CSE",
            "cgpa": 6.5,
            "tenth_pct": 70.0,
            "twelfth_pct": 75.0,
            "active_backlogs": 0,
        },
    ])

    elig_job_id = ObjectId()
    inelig_job_id = ObjectId()
    fake_db.database.job_profiles.docs.extend([
        {
            "_id": elig_job_id,
            "title": "Backend Engineer",
            "company": "Acme Robotics",
            "required_skills": ["Python", "SQL", "Docker", "Kubernetes"],
            "preferred_skills": ["Redis"],
            "description": "Build scalable Python & Docker microservices.",
            "jd_text": "Build scalable Python & Docker microservices with SQL and Kubernetes.",
            "rounds": ["Applied", "Online Assessment", "Technical Round 1", "Offer"],
            "eligibility_criteria": {"min_cgpa": 8.5},
        },
        {
            "_id": inelig_job_id,
            "title": "Elite AI Engineer",
            "company": "UltraCorp",
            "required_skills": ["PyTorch"],
            "eligibility_criteria": {"min_cgpa": 9.8},
        },
    ])

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Obsolete endpoints are removed (404)
        assert (await client.post("/api/interview/generate", headers=_auth_header(student_user), json={"role": "SWE"})).status_code == 404
        assert (await client.post("/api/resume/optimize", headers=_auth_header(student_user), json={"target_role": "SWE"})).status_code == 404

        # 2. Eligible placements returns only Acme Robotics for student_user
        elig_res = await client.get("/api/placements/eligible", headers=_auth_header(student_user))
        assert elig_res.status_code == 200
        assert [j["id"] for j in elig_res.json()] == [str(elig_job_id)]

        # 3. Ineligible student blocked from preparation context (403)
        blocked_res = await client.get(f"/api/preparation/{elig_job_id}/context", headers=_auth_header(inelig_user))
        assert blocked_res.status_code == 403

        # 4. Preparation context returns real gaps and roadmap
        ctx_res = await client.get(f"/api/preparation/{elig_job_id}/context", headers=_auth_header(student_user))
        assert ctx_res.status_code == 200
        ctx = ctx_res.json()
        assert "Python" in ctx["matching_skills"]
        assert "Docker" in ctx["missing_skills"]
        assert len(ctx["roadmap"]) > 0

        # 5. Roadmap topic completion persists in MongoDB
        first_topic_id = ctx["roadmap"][0]["id"]
        prog_res = await client.patch(
            f"/api/preparation/{elig_job_id}/progress",
            headers=_auth_header(student_user),
            json={"topic_id": first_topic_id, "completed": True},
        )
        assert prog_res.status_code == 200
        assert prog_res.json()["progress"]["completed_count"] == 1

        ctx_reloaded = (await client.get(f"/api/preparation/{elig_job_id}/context", headers=_auth_header(student_user))).json()
        assert ctx_reloaded["progress"]["completed_count"] == 1

        # 6. Missing AI API key returns explicit 503 (never fake AI text)
        for env_var in ("GEMINI_API_KEY", "GEMINI_API_URL", "GROQ_API_KEY", "OPENAI_API_KEY", "LLM_API_KEY", "LLM_API_URL", "LLM_PROVIDER"):
            monkeypatch.delenv(env_var, raising=False)
        for attr in ("GEMINI_API_KEY", "GEMINI_API_URL", "GROQ_API_KEY", "OPENAI_API_KEY", "LLM_API_KEY", "LLM_API_URL", "LLM_PROVIDER"):
            monkeypatch.setattr(gemini_client, attr, "")
        monkeypatch.setattr(gemini_client, "_DISCOVERED_MODEL", None)

        no_key_res = await client.post(
            f"/api/preparation/{elig_job_id}/chat",
            headers=_auth_header(student_user),
            json={"message": "How do I containerize a FastAPI app with Docker?"},
        )
        assert no_key_res.status_code == 503
        assert "GEMINI_API_KEY" in no_key_res.json()["detail"]

        # 7. Real Gemini REST call with ListModels auto-discovery fallback if initial model returns 404
        captured = {}

        class FakeResp:
            def __init__(self, status_code, payload):
                self.status_code = status_code
                self._payload = payload
                self.text = str(payload)

            def json(self):
                return self._payload

        def fake_get(url, headers=None, timeout=None):
            return FakeResp(
                200,
                {
                    "models": [
                        {
                            "name": "models/gemini-2.5-flash-custom",
                            "supportedGenerationMethods": ["generateContent"],
                        }
                    ]
                },
            )

        def fake_post(url, json=None, headers=None, timeout=None):
            if "gemini-2.5-flash-custom" not in url:
                return FakeResp(404, {"error": {"message": "Not found"}})
            captured["url"] = url
            captured["payload"] = json
            return FakeResp(
                200,
                {
                    "candidates": [
                        {
                            "content": {
                                "parts": [
                                    {"text": "For Acme Robotics, start by writing a multi-stage Dockerfile for your FastAPI service."}
                                ]
                            }
                        }
                    ]
                },
            )

        monkeypatch.setenv("GEMINI_API_KEY", "fake-live-key")
        monkeypatch.setattr(httpx, "get", fake_get)
        monkeypatch.setattr(httpx, "post", fake_post)

        chat_res = await client.post(
            f"/api/preparation/{elig_job_id}/chat",
            headers=_auth_header(student_user),
            json={"message": "How do I containerize a FastAPI app with Docker?"},
        )
        assert chat_res.status_code == 200
        assert "gemini-2.5-flash-custom" in captured["url"]
        assert "Acme Robotics" in captured["payload"]["systemInstruction"]["parts"][0]["text"]
        assert "Docker" in captured["payload"]["systemInstruction"]["parts"][0]["text"]
        assert chat_res.json()["reply"].startswith("For Acme Robotics")
        assert len(chat_res.json()["messages"]) == 2

        # History persists in context reload & can be cleared
        ctx_with_chat = (await client.get(f"/api/preparation/{elig_job_id}/context", headers=_auth_header(student_user))).json()
        assert len(ctx_with_chat["messages"]) == 2

        del_res = await client.delete(f"/api/preparation/{elig_job_id}/chat", headers=_auth_header(student_user))
        assert del_res.status_code == 200
        ctx_cleared = (await client.get(f"/api/preparation/{elig_job_id}/context", headers=_auth_header(student_user))).json()
        assert ctx_cleared["messages"] == []


def test_profile_parser_ignores_substrings_and_name_headers():
    from app.services.profile_parser import extract_education, extract_projects_detailed

    resume_text = (
        "Vamsi Krishna Yelugoti\n"
        "Education\n"
        "B.E in Information Science and Engineering CGPA: 9.3\n"
        "Dayananda Sagar College of Engineering\n"
        "Personal Projects\n"
        "• SmartPark - Parking Slot Booking System\n"
        "React.js, Node.js, PostgreSQL\n"
        "- Built implementing secure JWT auth and Database Management Systems (DBMS).\n"
        "Technical Skills\n"
        "Python, React, Node.js, PostgreSQL\n"
    )
    edu = extract_education(resume_text)
    assert any("B.E" in e["text"] for e in edu)
    assert not any("menting" in e["text"].lower() for e in edu)
    assert not any("ment systems" in e["text"].lower() for e in edu)

    projs = extract_projects_detailed(resume_text)
    assert len(projs) == 1
    assert projs[0]["title"] == "SmartPark - Parking Slot Booking System"
    assert "Vamsi" not in projs[0]["title"]


def test_multi_provider_groq_and_openai_api_keys(monkeypatch):
    from app.services import gemini_client

    for env_var in (
        "GEMINI_API_KEY",
        "GEMINI_API_URL",
        "GEMINI_MODEL",
        "GROQ_API_KEY",
        "GROQ_MODEL",
        "OPENAI_API_KEY",
        "OPENAI_MODEL",
        "LLM_API_KEY",
        "LLM_API_URL",
        "LLM_MODEL",
        "LLM_PROVIDER",
    ):
        monkeypatch.delenv(env_var, raising=False)

    for attr in ("GEMINI_API_KEY", "GEMINI_API_URL", "GROQ_API_KEY", "OPENAI_API_KEY", "LLM_API_KEY", "LLM_API_URL", "LLM_MODEL", "LLM_PROVIDER"):
        monkeypatch.setattr(gemini_client, attr, "")
    monkeypatch.setattr(gemini_client, "_DISCOVERED_MODEL", None)

    calls = []

    class FakeResp:
        def __init__(self, status_code, payload):
            self.status_code = status_code
            self._payload = payload
            self.text = str(payload)

        def json(self):
            return self._payload

    # 1. Explicit GROQ_API_KEY ignores stale GEMINI_API_URL/GEMINI_MODEL and hits Groq OpenAI-compatible endpoint
    def fake_post_groq(url, json=None, headers=None, timeout=None):
        calls.append({"url": url, "json": json, "headers": headers})
        return FakeResp(200, {"choices": [{"message": {"content": "Groq mentor reply for Docker."}}]})

    monkeypatch.setenv("GEMINI_API_URL", "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent")
    monkeypatch.setenv("GROQ_API_KEY", "gsk_test_key_123")
    monkeypatch.setattr(httpx, "post", fake_post_groq)

    reply = gemini_client.generate_chat_reply(
        messages=[{"role": "user", "content": "Explain Docker multi-stage builds"}],
        system_instruction="Target Role: Backend Engineer at Acme",
    )
    assert reply == "Groq mentor reply for Docker."
    assert calls[-1]["url"] == "https://api.groq.com/openai/v1/chat/completions"
    assert calls[-1]["headers"]["Authorization"] == "Bearer gsk_test_key_123"
    assert not calls[-1]["json"]["model"].startswith("gemini-")
    assert calls[-1]["json"]["messages"][0]["role"] == "system"
    assert "Acme" in calls[-1]["json"]["messages"][0]["content"]

    # 2. Pasting a Groq gsk_... key inside GEMINI_API_KEY auto-detects Groq + discovers active models if presets fail
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setattr(gemini_client, "_DISCOVERED_MODEL", None)
    monkeypatch.setenv("GEMINI_API_KEY", "gsk_pasted_into_gemini_env")

    def fake_get_groq_models(url, headers=None, timeout=None):
        assert url == "https://api.groq.com/openai/v1/models"
        assert headers["Authorization"] == "Bearer gsk_pasted_into_gemini_env"
        return FakeResp(200, {"data": [{"id": "whisper-large-v3"}, {"id": "custom-llama-70b-groq"}]})

    def fake_post_groq_fallback(url, json=None, headers=None, timeout=None):
        if json["model"] != "custom-llama-70b-groq":
            return FakeResp(400, {"error": {"message": "model_decommissioned"}})
        calls.append({"url": url, "json": json, "headers": headers})
        return FakeResp(200, {"choices": [{"message": {"content": "Discovered Groq model worked."}}]})

    monkeypatch.setattr(httpx, "get", fake_get_groq_models)
    monkeypatch.setattr(httpx, "post", fake_post_groq_fallback)

    reply2 = gemini_client.generate_text("Practice SQL joins")
    assert reply2 == "Discovered Groq model worked."
    assert calls[-1]["url"] == "https://api.groq.com/openai/v1/chat/completions"
    assert calls[-1]["json"]["model"] == "custom-llama-70b-groq"

    # 3. Any OpenAI-style sk-... or custom LLM_API_URL works seamlessly
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_URL", raising=False)
    monkeypatch.setattr(gemini_client, "_DISCOVERED_MODEL", None)
    monkeypatch.setenv("LLM_API_KEY", "sk-openai-any-key")
    monkeypatch.setattr(httpx, "post", fake_post_groq)

    reply3 = gemini_client.generate_text("Practice REST APIs")
    assert reply3 == "Groq mentor reply for Docker."
    assert calls[-1]["url"] == "https://api.openai.com/v1/chat/completions"
    assert calls[-1]["headers"]["Authorization"] == "Bearer sk-openai-any-key"

    monkeypatch.setenv("LLM_API_URL", "https://custom.llm.local/v1")
    monkeypatch.setenv("LLM_API_KEY", "custom-token")
    monkeypatch.setattr(gemini_client, "_DISCOVERED_MODEL", None)
    reply4 = gemini_client.generate_text("Explain indexing")
    assert reply4 == "Groq mentor reply for Docker."
    assert calls[-1]["url"] == "https://custom.llm.local/v1/chat/completions"
    assert calls[-1]["headers"]["Authorization"] == "Bearer custom-token"

    # 4. Invalid key returns explicit GeminiConfigError (503) and rate limit returns 429
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: FakeResp(401, {"error": {"message": "Invalid API Key"}}))
    with pytest.raises(gemini_client.GeminiConfigError) as exc_info:
        gemini_client.generate_text("Hi")
    assert exc_info.value.status_code == 503

    monkeypatch.setattr(httpx, "post", lambda *a, **kw: FakeResp(429, {"error": {"message": "Rate limit"}}))
    with pytest.raises(gemini_client.GeminiRateLimitError) as rl_info:
        gemini_client.generate_text("Hi")
    assert rl_info.value.status_code == 429







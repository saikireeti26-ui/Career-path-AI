"""
CareerPath AI — FastAPI Backend
REST API for all matching operations.
"""
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from database import init_db, get_db, User, Skill, Jobseeker, Employer, Job, Match
from matching_engine import compute_match, get_skill_gaps, compute_algorithm_metrics
from seed_data import seed
import json

# ── Pydantic Schemas ────────────────────────────────────────────────

class JobseekerCreate(BaseModel):
    name: str
    email: str
    skills: List[str]
    years_experience: int = 0
    qualification: str = ""
    preferred_location: str = ""
    expected_salary_min: float = 0
    expected_salary_max: float = 0
    job_type: str = ""
    bio: str = ""

class JobCreate(BaseModel):
    employer_id: int
    title: str
    description: str = ""
    location: str = ""
    salary_min: float = 0
    salary_max: float = 0
    experience_min: int = 0
    experience_max: int = 10
    job_type: str = ""
    required_skills: List[str] = []

class MatchAction(BaseModel):
    status: str  # shortlisted / rejected

class EmployerCreate(BaseModel):
    name: str
    email: str
    company_name: str = ""
    industry: str = ""

class LoginRequest(BaseModel):
    email: str
    password: str  # Dummy for now as per DB schema

class MockTestSubmission(BaseModel):
    jobseeker_id: int
    results: List[dict] # List of {skill_name: str, score: int, total: int}

# ── Init ────────────────────────────────────────────────────────────
app = FastAPI(title="CareerPath AI", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*", "http://localhost:3000", "http://localhost:8000", "http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()
    seed()

@app.get("/api/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok", "message": "CareerPath AI server is running"}

@app.post("/api/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    """Simple login that fetches profile by email."""
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        raise HTTPException(404, "Account not found. Please sign up.")
    
    # In a real app, verify password here
    return serialize_user_full(user)


# ── Helpers ─────────────────────────────────────────────────────────

def get_or_create_skill(db: Session, name: str) -> Skill:
    skill = db.query(Skill).filter(Skill.name == name).first()
    if not skill:
        skill = Skill(name=name)
        db.add(skill)
        db.flush()
    return skill

def serialize_jobseeker(js: Jobseeker):
    return {
        "id": js.id,
        "user_id": js.user_id,
        "name": js.user.name,
        "email": js.user.email,
        "skills": [s.name for s in js.skills],
        "years_experience": js.years_experience,
        "qualification": js.qualification,
        "preferred_location": js.preferred_location,
        "expected_salary_min": js.expected_salary_min,
        "expected_salary_max": js.expected_salary_max,
        "job_type": js.job_type,
        "bio": js.bio,
    }

def serialize_job(job: Job):
    return {
        "id": job.id,
        "employer_id": job.employer_id,
        "company": job.employer.company_name if job.employer else "",
        "title": job.title,
        "description": job.description,
        "location": job.location,
        "salary_min": job.salary_min,
        "salary_max": job.salary_max,
        "experience_min": job.experience_min,
        "experience_max": job.experience_max,
        "job_type": job.job_type,
        "required_skills": [s.name for s in job.required_skills],
        "is_active": job.is_active,
    }

def serialize_user_full(user: User):
    data = {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
    }
    if user.role == "jobseeker" and user.jobseeker:
        data["jobseeker_id"] = user.jobseeker.id
        data["details"] = serialize_jobseeker(user.jobseeker)
    elif user.role == "employer" and user.employer:
        data["employer_id"] = user.employer.id
        data["details"] = {
            "job_count": len(user.employer.jobs)
        }
    
    # Include test status
    if user.role == "jobseeker" and user.jobseeker:
        data["is_verified"] = all(r.passed for r in user.jobseeker.test_results) if user.jobseeker.test_results else False
        data["test_results"] = [
            {"skill": r.skill_name, "score": r.score, "total": r.total_questions, "passed": r.passed}
            for r in user.jobseeker.test_results
        ]
    return data


# ── Skill Endpoints ────────────────────────────────────────────────

@app.get("/api/skills")
def list_skills(db: Session = Depends(get_db)):
    return [{"id": s.id, "name": s.name} for s in db.query(Skill).order_by(Skill.name).all()]


# ── Jobseeker Endpoints ────────────────────────────────────────────

@app.get("/api/jobseekers")
def list_jobseekers(db: Session = Depends(get_db)):
    return [serialize_jobseeker(js) for js in db.query(Jobseeker).all()]

@app.get("/api/jobseekers/{js_id}")
def get_jobseeker(js_id: int, db: Session = Depends(get_db)):
    js = db.query(Jobseeker).filter(Jobseeker.id == js_id).first()
    if not js:
        raise HTTPException(404, "Jobseeker not found")
    return serialize_jobseeker(js)

@app.post("/api/jobseekers")
def create_jobseeker(data: JobseekerCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(400, "Email already exists")
    user = User(email=data.email, name=data.name, role="jobseeker")
    db.add(user)
    db.flush()
    js = Jobseeker(
        user_id=user.id,
        years_experience=data.years_experience,
        qualification=data.qualification,
        preferred_location=data.preferred_location,
        expected_salary_min=data.expected_salary_min,
        expected_salary_max=data.expected_salary_max,
        job_type=data.job_type,
        bio=data.bio,
    )
    db.add(js)
    db.flush()
    for sk_name in data.skills:
        js.skills.append(get_or_create_skill(db, sk_name))
    db.commit()
    db.refresh(user)
    return serialize_user_full(user)


# ── Employer Endpoints ─────────────────────────────────────────────

@app.get("/api/employers")
def list_employers(db: Session = Depends(get_db)):
    emps = db.query(Employer).all()
    return [{
        "id": e.id, "user_id": e.user_id,
        "name": e.user.name, "email": e.user.email,
        "company_name": e.company_name, "industry": e.industry,
        "job_count": len(e.jobs),
    } for e in emps]

@app.post("/api/employers")
def create_employer(data: EmployerCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(400, "Email already exists")
    user = User(email=data.email, name=data.name, role="employer")
    db.add(user)
    db.flush()
    emp = Employer(user_id=user.id, company_name=data.company_name, industry=data.industry)
    db.add(emp)
    db.commit()
    db.refresh(user)
    return serialize_user_full(user)


# ── Job Endpoints ──────────────────────────────────────────────────

@app.get("/api/jobs")
def list_jobs(db: Session = Depends(get_db)):
    return [serialize_job(j) for j in db.query(Job).filter(Job.is_active == True).all()]

@app.get("/api/jobs/{job_id}")
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")
    return serialize_job(job)

@app.post("/api/jobs")
def create_job(data: JobCreate, db: Session = Depends(get_db)):
    emp = db.query(Employer).filter(Employer.id == data.employer_id).first()
    if not emp:
        raise HTTPException(404, "Employer not found")
    job = Job(
        employer_id=data.employer_id, title=data.title,
        description=data.description, location=data.location,
        salary_min=data.salary_min, salary_max=data.salary_max,
        experience_min=data.experience_min, experience_max=data.experience_max,
        job_type=data.job_type,
    )
    db.add(job)
    db.flush()
    for sk_name in data.required_skills:
        job.required_skills.append(get_or_create_skill(db, sk_name))
    db.commit()
    db.refresh(job)
    return serialize_job(job)


# ── Matching Endpoints ─────────────────────────────────────────────

@app.get("/api/matches/jobseeker/{js_id}")
def matches_for_jobseeker(
    js_id: int,
    location: Optional[str] = None,
    job_type: Optional[str] = None,
    min_salary: Optional[float] = None,
    max_salary: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """Get AI-ranked job matches for a jobseeker, with optional filters."""
    js = db.query(Jobseeker).filter(Jobseeker.id == js_id).first()
    if not js:
        raise HTTPException(404, "Jobseeker not found")

    jobs_query = db.query(Job).filter(Job.is_active == True)
    if location:
        jobs_query = jobs_query.filter(Job.location.ilike(f"%{location}%"))
    if job_type:
        jobs_query = jobs_query.filter(Job.job_type == job_type)
    if min_salary is not None:
        jobs_query = jobs_query.filter(Job.salary_max >= min_salary)
    if max_salary is not None:
        jobs_query = jobs_query.filter(Job.salary_min <= max_salary)

    jobs = jobs_query.all()
    js_data = serialize_jobseeker(js)

    results = []
    for job in jobs:
        job_data = serialize_job(job)
        scores = compute_match(js_data, job_data)
        skill_gaps = get_skill_gaps(js_data["skills"], job_data["required_skills"])
        results.append({
            "job": job_data,
            "scores": scores,
            "skill_gaps": skill_gaps,
        })

    results.sort(key=lambda x: x["scores"]["overall_score"], reverse=True)
    return {"jobseeker": js_data, "matches": results}


@app.get("/api/matches/job/{job_id}")
def matches_for_job(
    job_id: int,
    min_experience: Optional[int] = None,
    max_experience: Optional[int] = None,
    location: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get AI-ranked candidate matches for a job posting."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")

    js_query = db.query(Jobseeker)
    if min_experience is not None:
        js_query = js_query.filter(Jobseeker.years_experience >= min_experience)
    if max_experience is not None:
        js_query = js_query.filter(Jobseeker.years_experience <= max_experience)
    if location:
        js_query = js_query.filter(Jobseeker.preferred_location.ilike(f"%{location}%"))

    jobseekers = js_query.all()
    job_data = serialize_job(job)

    results = []
    for js in jobseekers:
        js_data = serialize_jobseeker(js)
        scores = compute_match(js_data, job_data)
        skill_gaps = get_skill_gaps(js_data["skills"], job_data["required_skills"])
        results.append({
            "jobseeker": js_data,
            "scores": scores,
            "skill_gaps": skill_gaps,
        })

    results.sort(key=lambda x: x["scores"]["overall_score"], reverse=True)
    return {"job": job_data, "candidates": results}


@app.post("/api/matches/{match_id}/action")
def match_action(match_id: int, data: MatchAction, db: Session = Depends(get_db)):
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(404, "Match not found")
    match.status = data.status
    db.commit()
    return {"ok": True, "status": match.status}


@app.get("/api/matches/all")
def all_matches(db: Session = Depends(get_db)):
    """Compute all pairwise matches for reporting."""
    jobseekers = [serialize_jobseeker(js) for js in db.query(Jobseeker).all()]
    jobs = [serialize_job(j) for j in db.query(Job).filter(Job.is_active == True).all()]

    results = []
    for js in jobseekers:
        for job in jobs:
            scores = compute_match(js, job)
            results.append({
                "jobseeker_id": js["id"],
                "jobseeker_name": js["name"],
                "job_id": job["id"],
                "job_title": job["title"],
                "company": job["company"],
                **scores,
            })
    results.sort(key=lambda x: x["overall_score"], reverse=True)
    return results


# ── Algorithm Performance ───────────────────────────────────────────

@app.get("/api/algorithm/report")
def algorithm_report(db: Session = Depends(get_db)):
    """Auto-generated algorithm performance report from all match data."""
    jobseekers = [serialize_jobseeker(js) for js in db.query(Jobseeker).all()]
    jobs = [serialize_job(j) for j in db.query(Job).filter(Job.is_active == True).all()]

    all_matches = []
    for js in jobseekers:
        for job in jobs:
            scores = compute_match(js, job)
            all_matches.append(scores)

    metrics = compute_algorithm_metrics(all_matches)
    metrics["total_jobseekers"] = len(jobseekers)
    metrics["total_jobs"] = len(jobs)
    return metrics


# ── Mock Test Endpoints ──────────────────────────────────────────────

@app.get("/api/mock-test/questions")
def get_mock_questions(
    skills: List[str] = Query(...),
    per_skill: int = 5,
    seed: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Return at least `per_skill` questions per skill.
    Pulls from DB where available, and AI-generates deterministic questions to fill gaps.
    """
    import random
    from database import Question

    rnd = random.Random(seed or int(datetime.utcnow().timestamp()))

    def ai_generate(skill: str, count: int):
        bank = []
        templates = [
            (
                f"Which statement best describes {skill}?",
                [f"A programming paradigm related to {skill}",
                 f"A core concept/tool in {skill}",
                 f"A data storage format for {skill}",
                 f"Unrelated to software"],
                 1
            ),
            (
                f"In a real project using {skill}, which practice improves reliability?",
                ["Skipping tests", "Clear versioning and CI", "Hardcoding secrets", "Ignoring docs"],
                1
            ),
            (
                f"Common pitfall when working with {skill}?",
                ["Not handling errors", "Writing modular code", "Using linters", "Documenting APIs"],
                0
            ),
            (
                f"Which tool or library is often used with {skill}?",
                [f"{skill} CLI", "Version control", "Package manager", "Debugger"],
                rnd.choice([0,1,2,3])
            ),
            (
                f"What is the primary goal when applying {skill} in a product?",
                ["Increase complexity", "Deliver maintainable value", "Ignore user needs", "Avoid automation"],
                1
            ),
            (
                f"When debugging issues in {skill}, which approach helps first?",
                ["Add random logs", "Reproduce with minimal case", "Disable error handling", "Ignore warnings"],
                1
            ),
        ]
        for _ in range(count):
            t = rnd.choice(templates)
            # Shuffle options but keep track of correct index
            opts = t[1][:]
            correct_idx = t[2]
            indices = list(range(len(opts)))
            rnd.shuffle(indices)
            shuffled = [opts[i] for i in indices]
            new_correct = indices.index(correct_idx)
            bank.append({
                "id": None,
                "text": t[0],
                "options": shuffled,
                "correct": new_correct
            })
        return bank

    results = {}
    for skill in skills:
        existing = db.query(Question).filter(Question.skill_name == skill).limit(per_skill).all()
        out = []
        for q in existing:
            out.append({
                "id": q.id,
                "text": q.text,
                "options": json.loads(q.options),
                "correct": q.correct_option
            })
        if len(out) < per_skill:
            out.extend(ai_generate(skill, per_skill - len(out)))
        rnd.shuffle(out)
        results[skill] = out
    return results

@app.post("/api/mock-test/submit")
def submit_mock_test(data: MockTestSubmission, db: Session = Depends(get_db)):
    """Record mock test results for a jobseeker."""
    from database import MockTestResult
    
    for res in data.results:
        passed = res["score"] >= (res["total"] * 0.6) # 60% pass mark
        test_result = MockTestResult(
            jobseeker_id=data.jobseeker_id,
            skill_name=res["skill_name"],
            score=res["score"],
            total_questions=res["total"],
            passed=passed
        )
        db.add(test_result)
    
    db.commit()
    return {"status": "success", "message": "Test results recorded"}


# ── Serve Frontend ──────────────────────────────────────────────────

# Mount static files directory
app.mount("/static", StaticFiles(directory="."), name="static")

@app.get("/", response_class=FileResponse)
def serve_home():
    return FileResponse("frontend.html", media_type="text/html")

@app.get("/frontend", response_class=FileResponse)
def serve_frontend():
    return FileResponse("frontend.html", media_type="text/html")

@app.get("/getstarted", response_class=FileResponse)
def serve_getstarted():
    return FileResponse("getstarted.html", media_type="text/html")

@app.get("/login", response_class=FileResponse)
def serve_login():
    return FileResponse("login.html", media_type="text/html")

@app.get("/mock-test", response_class=FileResponse)
def serve_mock_test():
    return FileResponse("mock_test.html", media_type="text/html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)

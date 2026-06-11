"""
Seed data — 10 jobseekers + 10 job postings with realistic skills and profiles.
"""
from database import (
    init_db, SessionLocal, User, Skill, Jobseeker, Employer, Job,
    jobseeker_skills, job_skills, Question, MockTestResult
)
import json


SKILL_NAMES = [
    "Python", "JavaScript", "React", "Node.js", "SQL", "Machine Learning",
    "PyTorch", "TensorFlow", "NLP", "Data Analysis", "AWS", "Docker",
    "Kubernetes", "TypeScript", "Java", "C++", "Go", "Rust", "Spark",
    "Scala", "R", "Statistics", "Deep Learning", "Computer Vision",
    "MLOps", "FastAPI", "Django", "Flask", "PostgreSQL", "MongoDB",
    "Redis", "GraphQL", "HTML/CSS", "Figma", "Agile", "CI/CD",
    "Transformers", "A/B Testing", "Tableau", "Power BI",
    # Healthcare
    "Patient Care", "BLS/ACLS", "Medical Diagnostics", "EHR Systems", "Phlebotomy",
    # Education
    "Curriculum Design", "Online Tutoring", "Pedagogy", "LMS Management", "Student Mentoring",
    # Manufacturing/Engineering
    "AutoCAD", "Six Sigma", "PLC Programming", "Supply Chain", "Quality Control",
    # Finance/Banking
    "Accounting", "Financial Analysis", "Risk Management", "Banking Software", "Audit",
    # Sales/Marketing
    "Digital Marketing", "SEO/SEM", "CRM (Salesforce)", "Business Development", "Content Strategy"
]

JOBSEEKERS = [
    {"name": "Aisha Patel", "email": "aisha@demo.com", "skills": ["Python", "PyTorch", "Machine Learning", "MLOps", "SQL", "Deep Learning"], "years": 5, "qual": "M.Tech AI", "loc": "Mumbai", "sal_min": 15, "sal_max": 25, "job_type": "hybrid", "bio": "ML engineer with 5 years building production recommender systems."},
    {"name": "Carlos Rivera", "email": "carlos@demo.com", "skills": ["Python", "SQL", "Statistics", "R", "Data Analysis", "Tableau"], "years": 4, "qual": "M.Sc Data Science", "loc": "Remote", "sal_min": 12, "sal_max": 20, "job_type": "remote", "bio": "Data scientist passionate about statistical modeling and visualization."},
    {"name": "Dr. Sarah Miller", "email": "sarah.m@demo.com", "skills": ["Patient Care", "BLS/ACLS", "Medical Diagnostics", "EHR Systems"], "years": 8, "qual": "MD / MBBS", "loc": "Delhi", "sal_min": 20, "sal_max": 35, "job_type": "onsite", "bio": "Dedicated physician with expertise in geriatric care and diagnostics."},
    {"name": "John Doe", "email": "john.edu@demo.com", "skills": ["Pedagogy", "Curriculum Design", "LMS Management", "Online Tutoring"], "years": 6, "qual": "M.Ed Education", "loc": "Bangalore", "sal_min": 8, "sal_max": 15, "job_type": "remote", "bio": "Innovative educator specializing in K-12 online curriculum development."},
    {"name": "Vikram Singh", "email": "vikram@demo.com", "skills": ["AutoCAD", "Six Sigma", "Supply Chain", "Quality Control"], "years": 10, "qual": "B.E. Mechanical", "loc": "Pune", "sal_min": 10, "sal_max": 18, "job_type": "onsite", "bio": "Production manager with a decade of experience in automotive manufacturing."},
    {"name": "Elena Kovalev", "email": "elena@demo.com", "skills": ["Accounting", "Financial Analysis", "Audit", "Risk Management"], "years": 7, "qual": "CPA / CA", "loc": "Mumbai", "sal_min": 12, "sal_max": 22, "job_type": "hybrid", "bio": "Chartered accountant with deep experience in corporate audits and risk assessments."},
    {"name": "Mark Spencer", "email": "mark.s@demo.com", "skills": ["Digital Marketing", "SEO/SEM", "CRM (Salesforce)", "Business Development"], "years": 5, "qual": "MBA Marketing", "loc": "Remote", "sal_min": 9, "sal_max": 16, "job_type": "remote", "bio": "Growth marketer focused on conversion rate optimization and B2B lead generation."},
    {"name": "Yuki Tanaka", "email": "yuki@demo.com", "skills": ["Scala", "Spark", "Machine Learning", "A/B Testing", "Python", "SQL"], "years": 6, "qual": "M.Eng CS", "loc": "Hyderabad", "sal_min": 18, "sal_max": 30, "job_type": "onsite", "bio": "RecSys engineer building large-scale recommendation engines."},
    {"name": "Sara Okonkwo", "email": "sara@demo.com", "skills": ["NLP", "Transformers", "Python", "Deep Learning", "PyTorch", "Statistics"], "years": 3, "qual": "PhD NLP", "loc": "Chennai", "sal_min": 14, "sal_max": 24, "job_type": "hybrid", "bio": "NLP researcher focusing on transformer architectures and few-shot learning."},
    {"name": "Dmitri Volkov", "email": "dmitri@demo.com", "skills": ["Python", "Kubernetes", "Docker", "MLOps", "AWS", "CI/CD", "Go"], "years": 7, "qual": "B.Sc CS", "loc": "Bangalore", "sal_min": 25, "sal_max": 45, "job_type": "remote", "bio": "Platform engineer specializing in ML infrastructure and deployment pipelines."},
]

EMPLOYERS = [
    {"name": "DeepMind India", "email": "hr@deepmind.demo", "company": "DeepMind", "industry": "AI Research"},
    {"name": "Stripe India", "email": "talent@stripe.demo", "company": "Stripe", "industry": "FinTech"},
    {"name": "Apollo Hospitals", "email": "careers@apollo.demo", "company": "Apollo Hospitals", "industry": "Healthcare"},
    {"name": "Byju's Talent", "email": "hiring@byjus.demo", "company": "Byju's", "industry": "Education"},
    {"name": "Tata Motors", "email": "ops@tata.demo", "company": "Tata Motors", "industry": "Manufacturing"},
    {"name": "Airbnb India", "email": "hiring@airbnb.demo", "company": "Airbnb", "industry": "Travel Tech"},
]

JOBS = [
    {"emp_idx": 5, "title": "Data Analyst", "desc": "Drive product decisions with data insights and dashboards.", "loc": "Remote", "sal_min": 8, "sal_max": 16, "exp_min": 1, "exp_max": 5, "job_type": "remote", "skills": ["SQL", "Python", "Data Analysis", "Tableau", "Statistics"]},
]

MOCK_QUESTIONS = [
    # PYTHON (5 Questions)
    {"skill": "Python", "text": "What is the correct way to declare a list in Python?", "options": ["list = (1, 2, 3)", "list = [1, 2, 3]", "list = {1, 2, 3}", "list = <1, 2, 3>"], "correct": 1},
    {"skill": "Python", "text": "Which of these is used for multi-line comments in Python?", "options": ["//", "#", "\"\"\"", "/* */"], "correct": 2},
    {"skill": "Python", "text": "What does the 'len()' function do?", "options": ["Finds length of string/list", "Converts to lowercase", "Calculates mean", "Checks data type"], "correct": 0},
    {"skill": "Python", "text": "Which collection is ordered and changeable?", "options": ["Tuple", "Set", "Dictionary", "List"], "correct": 3},
    {"skill": "Python", "text": "How do you start a for loop in Python?", "options": ["for(i=0; i<10; i++)", "for i in range(10):", "foreach i in collection", "loop i to 10"], "correct": 1},
    # SQL (5 Questions)
    {"skill": "SQL", "text": "Which SQL statement is used to extract data from a database?", "options": ["GET", "EXTRACT", "SELECT", "QUERY"], "correct": 2},
    {"skill": "SQL", "text": "Which SQL statement is used to update data in a database?", "options": ["SAVE", "UPDATE", "MODIFY", "CHANGE"], "correct": 1},
    {"skill": "SQL", "text": "Which SQL statement is used to delete data from a database?", "options": ["REMOVE", "COLLAPSE", "DELETE", "DROP"], "correct": 2},
    {"skill": "SQL", "text": "Which SQL keyword is used to sort the result-set?", "options": ["SORT BY", "ORDER BY", "ARRANGE", "ALIGN"], "correct": 1},
    {"skill": "SQL", "text": "How do you select all columns from a table named 'Persons'?", "options": ["SELECT * FROM Persons", "SELECT [all] FROM Persons", "GET Persons", "SHOW Persons"], "correct": 0},
]



def seed():
    init_db()
    db = SessionLocal()

    # Create skills
    skill_map = {}
    for name in SKILL_NAMES:
        sk = db.query(Skill).filter(Skill.name == name).first()
        if not sk:
            sk = Skill(name=name)
            db.add(sk)
            db.flush()
        skill_map[name] = sk

    # Create jobseekers
    js_records = []
    for js in JOBSEEKERS:
        user = db.query(User).filter(User.email == js["email"]).first()
        if not user:
            user = User(email=js["email"], name=js["name"], role="jobseeker")
            db.add(user)
            db.flush()
            jobseeker = Jobseeker(
                user_id=user.id,
                years_experience=js["years"],
                qualification=js["qual"],
                preferred_location=js["loc"],
                expected_salary_min=js["sal_min"],
                expected_salary_max=js["sal_max"],
                job_type=js["job_type"],
                bio=js["bio"],
            )
            db.add(jobseeker)
            db.flush()
            for sk_name in js["skills"]:
                if sk_name in skill_map:
                    jobseeker.skills.append(skill_map[sk_name])
            js_records.append(jobseeker)

    # Create employers + jobs
    emp_records = []
    for emp in EMPLOYERS:
        user = db.query(User).filter(User.email == emp["email"]).first()
        if not user:
            user = User(email=emp["email"], name=emp["name"], role="employer")
            db.add(user)
            db.flush()
            employer = Employer(
                user_id=user.id,
                company_name=emp["company"],
                industry=emp["industry"],
            )
            db.add(employer)
            db.flush()
        else:
            employer = db.query(Employer).filter(Employer.user_id == user.id).first()
        emp_records.append(employer)

    job_records = []
    for j in JOBS:
        emp = emp_records[j["emp_idx"]]
        existing_job = db.query(Job).filter(Job.employer_id == emp.id, Job.title == j["title"]).first()
        if not existing_job:
            job = Job(
                employer_id=emp.id,
                title=j["title"],
                description=j["desc"],
                location=j["loc"],
                salary_min=j["sal_min"],
                salary_max=j["sal_max"],
                experience_min=j["exp_min"],
                experience_max=j["exp_max"],
                job_type=j["job_type"],
            )
            db.add(job)
            db.flush()
            for sk_name in j["skills"]:
                if sk_name in skill_map:
                    job.required_skills.append(skill_map[sk_name])
            job_records.append(job)

    # Create questions
    for q in MOCK_QUESTIONS:
        existing_q = db.query(Question).filter(Question.text == q["text"]).first()
        if not existing_q:
            question = Question(
                skill_name=q["skill"],
                text=q["text"],
                options=json.dumps(q["options"]),
                correct_option=q["correct"]
            )
            db.add(question)

    db.commit()
    print(f"Update seeded: new records added where missing.")
    db.close()


if __name__ == "__main__":
    seed()

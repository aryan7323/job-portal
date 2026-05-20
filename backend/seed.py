"""
Run this ONCE after app.py to populate sample data:
    python seed.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app import app
from models import db, User, Job, Application

EMPLOYERS = [
    {"name": "TechCorp India",   "email": "hr@techcorp.com",   "password": "pass123"},
    {"name": "StartupHub",       "email": "jobs@startuphub.in", "password": "pass123"},
    {"name": "DataSolutions Ltd","email": "recruit@dataso.com", "password": "pass123"},
]

SEEKERS = [
    {"name": "Arjun Sharma",  "email": "arjun@gmail.com",  "password": "pass123"},
    {"name": "Priya Singh",   "email": "priya@gmail.com",  "password": "pass123"},
    {"name": "Rahul Verma",   "email": "rahul@gmail.com",  "password": "pass123"},
]

JOBS = [
    {
        "title": "Python Backend Developer",
        "company": "TechCorp India",
        "location": "Bangalore",
        "job_type": "Full-time",
        "salary": "₹6–10 LPA",
        "description": "We are looking for a skilled Python developer to build scalable REST APIs using Flask and FastAPI. You will work with a cross-functional team in an agile environment.",
        "requirements": "Python 3.x, Flask or FastAPI, SQLAlchemy, REST APIs, Git. 0–2 years experience. B.Tech in CS or related field.",
        "employer_idx": 0
    },
    {
        "title": "React Frontend Developer",
        "company": "StartupHub",
        "location": "Remote",
        "job_type": "Remote",
        "salary": "₹5–8 LPA",
        "description": "Build modern, responsive UIs for our SaaS products. You'll collaborate closely with designers and backend engineers.",
        "requirements": "React.js, HTML/CSS, JavaScript ES6+, REST API integration, Git. Portfolio of projects required.",
        "employer_idx": 1
    },
    {
        "title": "Data Science Intern",
        "company": "DataSolutions Ltd",
        "location": "Hyderabad",
        "job_type": "Internship",
        "salary": "₹15,000/month",
        "description": "6-month internship working on real ML projects. Help build predictive models for our clients in fintech and healthcare.",
        "requirements": "Python, Pandas, Scikit-learn, Jupyter Notebook. Final year B.Tech students preferred.",
        "employer_idx": 2
    },
    {
        "title": "Full Stack Developer",
        "company": "TechCorp India",
        "location": "Pune",
        "job_type": "Full-time",
        "salary": "₹8–14 LPA",
        "description": "End-to-end development of web applications. Own features from database to UI. Mentorship from senior engineers.",
        "requirements": "Python/Node.js backend, React frontend, SQL, Docker basics. 1–3 years experience preferred.",
        "employer_idx": 0
    },
    {
        "title": "DevOps Engineer",
        "company": "StartupHub",
        "location": "Chennai",
        "job_type": "Full-time",
        "salary": "₹7–12 LPA",
        "description": "Set up and maintain CI/CD pipelines, manage cloud infrastructure on AWS, and keep our services running at 99.9% uptime.",
        "requirements": "Linux, AWS or GCP, Docker, Kubernetes basics, CI/CD tools (GitHub Actions, Jenkins).",
        "employer_idx": 1
    },
    {
        "title": "Machine Learning Engineer",
        "company": "DataSolutions Ltd",
        "location": "Bangalore",
        "job_type": "Full-time",
        "salary": "₹10–18 LPA",
        "description": "Design and deploy production ML models. Work on NLP, computer vision, and time-series forecasting projects.",
        "requirements": "Python, TensorFlow or PyTorch, MLflow, REST API deployment. Strong math fundamentals.",
        "employer_idx": 2
    },
]

with app.app_context():
    db.create_all()

    # Clear existing
    Application.query.delete()
    Job.query.delete()
    User.query.delete()
    db.session.commit()

    # Create employers
    employer_users = []
    for e in EMPLOYERS:
        u = User(name=e['name'], email=e['email'], role='employer')
        u.set_password(e['password'])
        db.session.add(u)
        employer_users.append(u)
    db.session.flush()

    # Create seekers
    seeker_users = []
    for s in SEEKERS:
        u = User(name=s['name'], email=s['email'], role='seeker')
        u.set_password(s['password'])
        db.session.add(u)
        seeker_users.append(u)
    db.session.flush()

    # Create jobs
    job_objs = []
    for j in JOBS:
        job = Job(
            title        = j['title'],
            company      = j['company'],
            location     = j['location'],
            job_type     = j['job_type'],
            salary       = j['salary'],
            description  = j['description'],
            requirements = j['requirements'],
            employer_id  = employer_users[j['employer_idx']].id
        )
        db.session.add(job)
        job_objs.append(job)
    db.session.flush()

    # Sample applications
    Application(seeker_id=seeker_users[0].id, job_id=job_objs[0].id,
                cover_letter="I am a final year CS student with strong Python skills.", status="Shortlisted")
    db.session.add(Application(seeker_id=seeker_users[0].id, job_id=job_objs[0].id,
                cover_letter="I am a final year CS student with strong Python skills.", status="Shortlisted"))
    db.session.add(Application(seeker_id=seeker_users[1].id, job_id=job_objs[1].id,
                cover_letter="I have built 3 React projects and a portfolio website.", status="Applied"))
    db.session.add(Application(seeker_id=seeker_users[2].id, job_id=job_objs[2].id,
                cover_letter="I want to apply my ML coursework to real-world problems.", status="Reviewed"))

    db.session.commit()
    print("✅ Sample data seeded successfully!")
    print("\nTest accounts:")
    print("  Employer: hr@techcorp.com     / pass123")
    print("  Seeker:   arjun@gmail.com     / pass123")

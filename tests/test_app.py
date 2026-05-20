"""
Run tests with:
    cd job-portal
    pytest tests/ -v
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

import pytest
from app import app
from models import db, User, Job, Application

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()

def register_user(client, name, email, password, role):
    return client.post('/register', data={
        'name': name, 'email': email,
        'password': password, 'role': role
    }, follow_redirects=True)

def login_user(client, email, password):
    return client.post('/login', data={
        'email': email, 'password': password
    }, follow_redirects=True)

# ── Test 1: Home page loads ──────────────────────────────
def test_home_page(client):
    res = client.get('/')
    assert res.status_code == 200
    assert b'JobPortal' in res.data

# ── Test 2: User registration ────────────────────────────
def test_register_seeker(client):
    res = register_user(client, 'Arjun', 'arjun@test.com', 'pass123', 'seeker')
    assert res.status_code == 200
    assert b'Welcome' in res.data or b'Dashboard' in res.data

# ── Test 3: Duplicate email blocked ──────────────────────
def test_duplicate_email(client):
    register_user(client, 'Arjun', 'arjun@test.com', 'pass123', 'seeker')
    res = register_user(client, 'Arjun2', 'arjun@test.com', 'pass456', 'seeker')
    assert b'already registered' in res.data

# ── Test 4: Login works ───────────────────────────────────
def test_login(client):
    register_user(client, 'Priya', 'priya@test.com', 'pass123', 'seeker')
    client.get('/logout')
    res = login_user(client, 'priya@test.com', 'pass123')
    assert b'Welcome back' in res.data or b'Dashboard' in res.data

# ── Test 5: Wrong password rejected ──────────────────────
def test_wrong_password(client):
    register_user(client, 'Rahul', 'rahul@test.com', 'pass123', 'seeker')
    client.get('/logout')
    res = login_user(client, 'rahul@test.com', 'wrongpass')
    assert b'Invalid' in res.data

# ── Test 6: Employer can post a job ──────────────────────
def test_post_job(client):
    register_user(client, 'HR', 'hr@company.com', 'pass123', 'employer')
    res = client.post('/jobs/post', data={
        'title': 'Test Developer', 'company': 'TestCo',
        'location': 'Delhi', 'job_type': 'Full-time',
        'salary': '5 LPA',
        'description': 'Build cool things.',
        'requirements': 'Python, Flask.'
    }, follow_redirects=True)
    assert res.status_code == 200
    with app.app_context():
        job = Job.query.filter_by(title='Test Developer').first()
        assert job is not None

# ── Test 7: Seeker cannot post a job ─────────────────────
def test_seeker_cannot_post_job(client):
    register_user(client, 'Seeker', 'seeker@test.com', 'pass123', 'seeker')
    res = client.post('/jobs/post', data={
        'title': 'Fake Job', 'company': 'X',
        'location': 'Y', 'job_type': 'Full-time',
        'description': 'D', 'requirements': 'R'
    }, follow_redirects=True)
    assert b'Only employers' in res.data

# ── Test 8: Jobs listing page ─────────────────────────────
def test_jobs_page(client):
    res = client.get('/jobs')
    assert res.status_code == 200

# ── Test 9: Apply for a job ───────────────────────────────
def test_apply_for_job(client):
    with app.app_context():
        register_user(client, 'Emp', 'emp@co.com', 'pass123', 'employer')
        client.post('/jobs/post', data={
            'title': 'Dev', 'company': 'Co', 'location': 'MH',
            'job_type': 'Full-time', 'description': 'Desc', 'requirements': 'Req'
        })
        client.get('/logout')
        register_user(client, 'Candidate', 'cand@test.com', 'pass123', 'seeker')
        job = Job.query.first()
        res = client.post(f'/jobs/{job.id}/apply',
                          data={'cover_letter': 'I am great.'},
                          follow_redirects=True)
        assert b'Application submitted' in res.data

# ── Test 10: Logout works ─────────────────────────────────
def test_logout(client):
    register_user(client, 'Test', 'test@test.com', 'pass123', 'seeker')
    res = client.get('/logout', follow_redirects=True)
    assert res.status_code == 200

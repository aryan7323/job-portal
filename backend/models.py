from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'

    id         = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(100), nullable=False)
    email      = db.Column(db.String(120), unique=True, nullable=False)
    password   = db.Column(db.String(200), nullable=False)
    role       = db.Column(db.String(20), nullable=False)  # 'seeker' or 'employer'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    jobs_posted  = db.relationship('Job',         backref='employer', lazy=True)
    applications = db.relationship('Application', backref='seeker',   lazy=True)

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)

    def __repr__(self):
        return f'<User {self.email} ({self.role})>'


class Job(db.Model):
    __tablename__ = 'jobs'

    id           = db.Column(db.Integer, primary_key=True)
    title        = db.Column(db.String(150), nullable=False)
    company      = db.Column(db.String(150), nullable=False)
    location     = db.Column(db.String(100), nullable=False)
    job_type     = db.Column(db.String(50),  nullable=False)   # Full-time, Part-time, Remote, Internship
    salary       = db.Column(db.String(80),  default='Not disclosed')
    description  = db.Column(db.Text,        nullable=False)
    requirements = db.Column(db.Text,        nullable=False)
    is_active    = db.Column(db.Boolean,     default=True)
    created_at   = db.Column(db.DateTime,    default=datetime.utcnow)
    employer_id  = db.Column(db.Integer,     db.ForeignKey('users.id'), nullable=False)

    # Relationships
    applications = db.relationship('Application', backref='job', lazy=True)

    @property
    def application_count(self):
        return len(self.applications)

    def __repr__(self):
        return f'<Job {self.title} @ {self.company}>'


class Application(db.Model):
    __tablename__ = 'applications'

    id           = db.Column(db.Integer, primary_key=True)
    seeker_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    job_id       = db.Column(db.Integer, db.ForeignKey('jobs.id'),  nullable=False)
    cover_letter = db.Column(db.Text, default='')
    status       = db.Column(db.String(30), default='Applied')  # Applied, Reviewed, Shortlisted, Rejected
    applied_at   = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Application seeker={self.seeker_id} job={self.job_id} status={self.status}>'

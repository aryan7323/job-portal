from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from models import db, User, Job, Application
from datetime import datetime
import os

app = Flask(__name__, template_folder='../frontend/templates',
            static_folder='../frontend/static')

app.secret_key = 'your-secret-key-change-this-in-production'
import pathlib; DB_PATH = pathlib.Path(__file__).parent.parent / 'data' / 'jobportal.db'; DB_PATH.parent.mkdir(exist_ok=True)
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_PATH}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# ─── Helper ────────────────────────────────────────────────
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def get_current_user():
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None

# ─── Auth Routes ───────────────────────────────────────────
@app.route('/')
def index():
    jobs = Job.query.filter_by(is_active=True).order_by(Job.created_at.desc()).limit(6).all()
    return render_template('index.html', jobs=jobs, user=get_current_user())

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name     = request.form['name'].strip()
        email    = request.form['email'].strip().lower()
        password = request.form['password']
        role     = request.form['role']   # 'seeker' or 'employer'

        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return redirect(url_for('register'))

        user = User(name=name, email=email, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        session['user_id'] = user.id
        flash(f'Welcome, {name}!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form['email'].strip().lower()
        password = request.form['password']
        user     = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            session['user_id'] = user.id
            flash(f'Welcome back, {user.name}!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid email or password.', 'error')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('index'))

# ─── Dashboard ─────────────────────────────────────────────
@app.route('/dashboard')
@login_required
def dashboard():
    user = get_current_user()
    if user.role == 'employer':
        jobs         = Job.query.filter_by(employer_id=user.id).order_by(Job.created_at.desc()).all()
        applications = Application.query.join(Job).filter(Job.employer_id == user.id).all()
        return render_template('dashboard_employer.html', user=user, jobs=jobs, applications=applications)
    else:
        applications = Application.query.filter_by(seeker_id=user.id).order_by(Application.applied_at.desc()).all()
        return render_template('dashboard_seeker.html', user=user, applications=applications)

# ─── Jobs ──────────────────────────────────────────────────
@app.route('/jobs')
def jobs():
    keyword  = request.args.get('q', '')
    location = request.args.get('location', '')
    job_type = request.args.get('type', '')

    query = Job.query.filter_by(is_active=True)
    if keyword:
        query = query.filter(
            (Job.title.ilike(f'%{keyword}%')) |
            (Job.company.ilike(f'%{keyword}%')) |
            (Job.description.ilike(f'%{keyword}%'))
        )
    if location:
        query = query.filter(Job.location.ilike(f'%{location}%'))
    if job_type:
        query = query.filter(Job.job_type == job_type)

    jobs = query.order_by(Job.created_at.desc()).all()
    return render_template('jobs.html', jobs=jobs, user=get_current_user(),
                           keyword=keyword, location=location, job_type=job_type)

@app.route('/jobs/<int:job_id>')
def job_detail(job_id):
    job  = Job.query.get_or_404(job_id)
    user = get_current_user()
    already_applied = False
    if user and user.role == 'seeker':
        already_applied = Application.query.filter_by(
            seeker_id=user.id, job_id=job.id).first() is not None
    return render_template('job_detail.html', job=job, user=user, already_applied=already_applied)

@app.route('/jobs/post', methods=['GET', 'POST'])
@login_required
def post_job():
    user = get_current_user()
    if user.role != 'employer':
        flash('Only employers can post jobs.', 'error')
        return redirect(url_for('jobs'))

    if request.method == 'POST':
        job = Job(
            title        = request.form['title'],
            company      = request.form['company'],
            location     = request.form['location'],
            job_type     = request.form['job_type'],
            salary       = request.form.get('salary', ''),
            description  = request.form['description'],
            requirements = request.form['requirements'],
            employer_id  = user.id
        )
        db.session.add(job)
        db.session.commit()
        flash('Job posted successfully!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('post_job.html', user=user)

@app.route('/jobs/<int:job_id>/delete', methods=['POST'])
@login_required
def delete_job(job_id):
    job  = Job.query.get_or_404(job_id)
    user = get_current_user()
    if job.employer_id != user.id:
        flash('Not authorised.', 'error')
        return redirect(url_for('dashboard'))
    Application.query.filter_by(job_id=job.id).delete()
    db.session.delete(job)
    db.session.commit()
    flash('Job deleted.', 'success')
    return redirect(url_for('dashboard'))

# ─── Applications ──────────────────────────────────────────
@app.route('/jobs/<int:job_id>/apply', methods=['POST'])
@login_required
def apply_job(job_id):
    user = get_current_user()
    if user.role != 'seeker':
        flash('Only job seekers can apply.', 'error')
        return redirect(url_for('job_detail', job_id=job_id))

    if Application.query.filter_by(seeker_id=user.id, job_id=job_id).first():
        flash('You have already applied.', 'error')
        return redirect(url_for('job_detail', job_id=job_id))

    app_obj = Application(
        seeker_id    = user.id,
        job_id       = job_id,
        cover_letter = request.form.get('cover_letter', '')
    )
    db.session.add(app_obj)
    db.session.commit()
    flash('Application submitted!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/applications/<int:app_id>/status', methods=['POST'])
@login_required
def update_status(app_id):
    application = Application.query.get_or_404(app_id)
    user        = get_current_user()
    if application.job.employer_id != user.id:
        flash('Not authorised.', 'error')
        return redirect(url_for('dashboard'))
    application.status = request.form['status']
    db.session.commit()
    flash('Status updated.', 'success')
    return redirect(url_for('dashboard'))

# ─── API (for AJAX) ────────────────────────────────────────
@app.route('/api/jobs')
def api_jobs():
    jobs = Job.query.filter_by(is_active=True).order_by(Job.created_at.desc()).all()
    return jsonify([{
        'id': j.id, 'title': j.title, 'company': j.company,
        'location': j.location, 'job_type': j.job_type, 'salary': j.salary
    } for j in jobs])

# ─── Init DB ───────────────────────────────────────────────
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("✅  Database ready.")
    app.run(debug=True, port=5000)

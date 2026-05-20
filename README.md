# 💼 JobPortal — Full Stack Web App

> A full-stack job portal where employers post jobs and seekers apply — built with Python, Flask, and SQLite.

---

## 🚀 Live Demo

> Run locally with the steps below. Screenshots below ↓

---

## ✨ Features

**For Job Seekers**
- 🔍 Browse and search jobs by keyword, location, and type
- 📋 Apply with a cover letter
- 📊 Track application status (Applied → Reviewed → Shortlisted)

**For Employers**
- ✍️ Post, manage, and delete job listings
- 👥 View all applicants for your jobs
- 🔄 Update applicant status in real time

**General**
- 🔐 Secure authentication with hashed passwords
- 🗄️ SQLite database with SQLAlchemy ORM
- 📱 Responsive design (mobile + desktop)
- 🧪 10 automated tests with Pytest
- 🌐 REST API endpoint (`/api/jobs`)

---

## 🛠 Tech Stack

| Layer     | Technology         |
|-----------|--------------------|
| Backend   | Python 3.11, Flask |
| Database  | SQLite + SQLAlchemy|
| Frontend  | HTML5, CSS3, Jinja2|
| Auth      | Werkzeug (bcrypt)  |
| Testing   | Pytest             |

---

## ⚙️ How to Run Locally

```bash
# 1. Clone the project
git clone https://github.com/YOUR_USERNAME/job-portal.git
cd job-portal

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app (creates DB automatically)
cd backend
python app.py

# 5. (Optional) Load sample data
python seed.py
```

Visit: **http://localhost:5000**

---

## 🧪 Run Tests

```bash
pytest tests/ -v
```

Expected: **10 tests passing**

---

## 📁 Project Structure

```
job-portal/
├── backend/
│   ├── app.py          ← Flask routes and app setup
│   ├── models.py       ← User, Job, Application models
│   └── seed.py         ← Sample data script
├── frontend/
│   ├── templates/      ← Jinja2 HTML templates
│   └── static/
│       ├── css/style.css
│       └── js/main.js
├── data/               ← SQLite database (auto-created)
├── tests/
│   └── test_app.py     ← 10 Pytest test cases
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🔑 Test Accounts (after seed.py)

| Role     | Email                | Password |
|----------|----------------------|----------|
| Employer | hr@techcorp.com      | pass123  |
| Seeker   | arjun@gmail.com      | pass123  |

---

## 📚 What I Learned

- Building REST APIs with Flask
- Database design and ORM with SQLAlchemy
- Session-based authentication with password hashing
- Jinja2 templating and HTML forms
- Writing automated tests with Pytest

---

## 🔮 Future Improvements

- [ ] Resume/PDF upload for applicants
- [ ] Email notifications on status change
- [ ] Admin panel for managing all users
- [ ] Deploy to Render / Railway (free hosting)

---

## 👨‍💻 Author

**Your Name** — Final Year B.Tech CS Student  
[LinkedIn](https://linkedin.com) · [GitHub](https://github.com)

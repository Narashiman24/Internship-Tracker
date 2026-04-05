# Internship Tracker

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-lightgrey)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3-green)

A full-stack web application for tracking internship applications, built with Flask and MySQL. Includes bcrypt authentication, application status filtering, and an ML-powered resume scorer that uses TF-IDF cosine similarity to match your resume against each job description.

---

## Features

- **Account system** — register, log in, log out with bcrypt-hashed passwords
- **Application dashboard** — view all applications with filter by status, company, and job title
- **Add / edit / delete applications** — track title, company, deadline, status, and date applied
- **Resume scoring** — paste your resume when adding an application; the app scores it 0–100 against the job description using TF-IDF cosine similarity

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Flask, Flask-MySQLdb |
| Database | MySQL 8 |
| Auth | bcrypt |
| ML scoring | scikit-learn (TF-IDF + cosine similarity) |
| Frontend | Jinja2 templates, Bootstrap 5 |

---

## Setup

### 1. Clone and install dependencies

```bash
git clone <repo-url> && cd internship_tracker_project_FINAL
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Create the database

```bash
mysql -u root -p < schema.sql
```

This creates the `internship_tracker` database and all four tables.

### 3. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in your MySQL credentials and a random secret key:

```
FLASK_SECRET_KEY=some_long_random_string
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DB=internship_tracker
FLASK_DEBUG=false
```

### 4. Run the app

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000).

---

## How the Resume Scorer Works

When you add an application, you paste in your resume text and the job description. The scorer converts both to TF-IDF vectors and computes cosine similarity:

```
score = cosine_similarity(tfidf(resume), tfidf(job_description)) × 100
```

A score of 0 means no vocabulary overlap; a score near 100 means the resume and job description use nearly identical language and keyword weighting. This gives a more meaningful signal than keyword counting — common words like "the" are down-weighted automatically by IDF.

---

## Project Structure

```
internship_tracker_project_FINAL/
├── app.py              # Flask routes and MySQL queries
├── resume_utils.py     # TF-IDF resume scoring
├── schema.sql          # CREATE TABLE statements
├── requirements.txt
├── .env.example        # Environment variable template
├── .gitignore
└── templates/
    ├── base.html
    ├── index.html
    ├── register.html
    ├── login.html
    ├── dashboard.html
    ├── add_application.html
    └── edit_application.html
```

---

## Database Schema

```
Users          — User_ID, Name, Email, Password (bcrypt), Major, Year
Companies      — Company_ID, Name, Website, Industry
Internships    — Internship_ID, Title, Description, Deadline, Company_ID
Applications   — Application_ID, User_ID, Internship_ID, Status, Date_Applied, Resume_Score
```

---

## Why I Built This

I was applying to internships junior year and tracking everything in a spreadsheet. It worked, but I couldn't search by keyword, couldn't see trends, and had no way to know if my resume was even relevant to what I was applying for. This app solves all three: persistent storage, server-side filtering, and an actual similarity score instead of a gut check.

---

## Future Work

- [ ] Deploy on Railway or Render with a managed MySQL instance
- [ ] Add a Chart.js status-breakdown chart to the dashboard
- [ ] Show which keywords are driving the resume score (top TF-IDF terms)
- [ ] Email reminders for upcoming deadlines

---

## License

MIT

# Student Grade API — Flask + SQLite

A Flask REST API that manages student records using an SQLite database instead of a hardcoded list.

## Features
- Full CRUD: Create, Read, Update, Delete students
- SQLite persistent storage (no array resets on restart)
- Automatic Pass/Fail remarks (grade >= 75 = Pass)
- Analytics summary endpoint
- Input validation and error handling
- Ready to deploy on Render

## Routes

| URL | Method | Description |
|-----|--------|-------------|
| `/students` | GET | HTML table of all students |
| `/add_student_form` | GET | HTML form to add a student |
| `/add_student` | POST | Submit new student (form) |
| `/edit_student/<id>` | GET/POST | Edit a student |
| `/delete_student/<id>` | GET | Delete a student |
| `/api/students` | GET | All students as JSON |
| `/api/student/<id>` | GET | One student as JSON |
| `/api/summary` | GET | Analytics: average, pass/fail counts |

## Run Locally

```bash
pip install flask gunicorn
python app.py
```

Then open: http://127.0.0.1:5000

## Deploy on Render

1. Push all files to your GitHub repository (named after you).
2. Connect the repo on render.com → New → Web Service.
3. Render will auto-detect `Procfile` and deploy.

> **Note:** SQLite stores data in `students.db` in the project folder. On Render's free tier, the file system resets on redeploy. For persistent production data, upgrade to a PostgreSQL add-on.

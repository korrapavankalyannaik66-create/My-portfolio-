import hmac
import os
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-to-a-random-secret-key")

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "portfolio.db")
ADMIN_USERNAME = "PAVAN"
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Pavan@123")

@app.route("/resume")
def download_resume():
    static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
    return send_from_directory(
        static_dir,
        "Korra_Pavan_Kalyan_Naik_Resume.pdf",
        as_attachment=False,
    )

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT,
                location TEXT,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        # Safely add columns if portfolio.db already existed from an earlier version
        cols = [row[1] for row in conn.execute("PRAGMA table_info(messages)").fetchall()]
        if "phone" not in cols:
            conn.execute("ALTER TABLE messages ADD COLUMN phone TEXT")
        if "location" not in cols:
            conn.execute("ALTER TABLE messages ADD COLUMN location TEXT")
        conn.commit()


def check_auth(username, password):
    if not username or not password:
        return False
    return hmac.compare_digest(username, ADMIN_USERNAME) and hmac.compare_digest(password, ADMIN_PASSWORD)


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("inbox_authenticated"):
            return redirect(url_for("login", next=request.path))
        return f(*args, **kwargs)

    return decorated


PORTFOLIO_DATA = {
    "name": "Korra Pavan Kalyan Naik",
    "tagline": "Full-Stack Python Developer, Cloud & AI Intern & Freelance Writer",
    "location": "Visakhapatnam, India",
    "education": "B.Tech Final Year (Graduating May 2027) — Andhra University",
    "email": "korrapavankalyannaik66gmail.com",
    "github": "https://github.com/yourusername",
    "linkedin": "https://www.linkedin.com/in/pavan-kalyan-naik-korra-70a283449",
    "about": (
        "Final-year B.Tech student and remote freelance writer with hands-on internship experience "
        "in cloud computing, AWS, UI/UX, and agentic AI. Builds full-stack Python web apps "
        "(Flask, FastAPI, SQLite, REST APIs, JSON) alongside high-retention scripts, "
        "ghostwriting, and technical articles."
    ),
    "skills": {
        "Frontend & UI/UX": ["HTML", "CSS", "UI/UX", "3D CSS Animations", "Responsive Design"],
        "Backend, APIs & Data": ["Python", "Flask", "FastAPI", "SQLite", "SQL", "REST APIs", "JSON", "DSA"],
        "Cloud, AI/ML & Writing": ["AWS", "Cloud Computing", "AI/ML Concepts", "Agentic AI", "Scriptwriting", "Ghostwriting"]
    },
    "experience": [
        {
            "role": "Cloud Computing, AWS & UI/UX Intern (6 Months)",
            "company": "Code On Tech Pvt. Ltd.",
            "location": "Tirupati",
            "period": "6 Months Internship",
            "highlights": [
                "Worked on cloud computing workflows and AWS services to support scalable application hosting and deployment.",
                "Designed clean, user-friendly interfaces and interactive user flows following UI/UX best practices."
            ]
        },
        {
            "role": "Summer Intern — AWS",
            "company": "HMIES Pvt. Ltd.",
            "location": "Visakhapatnam",
            "period": "Summer Internship",
            "highlights": [
                "Gained practical exposure to AWS cloud infrastructure, configuration, and cloud-based application workflows."
            ]
        },
        {
            "role": "Summer Intern — Agentic AI",
            "company": "Data Pro Pvt. Ltd.",
            "location": "Visakhapatnam (Vizag)",
            "period": "Summer Internship",
            "highlights": [
                "Explored agentic AI workflows, autonomous task orchestration, and applied AI/ML concepts."
            ]
        }
    ],
    "projects": [
        {
            "title": "Smart Travel Assistant AI",
            "tech": "Python, Flask, SQLite, JSON, AI/ML Concepts, Render",
            "description": "AI-assisted trip planning web app that builds itineraries, estimates budgets, structures JSON trip data, and suggests smart routes.",
            "badge": "Live on Render",
            "link": "https://wanderai-lj43.onrender.com/"
        },
        {
            "title": "EcoLoop — E-Waste Recycling Platform",
            "tech": "Python, Flask, HTML, CSS, SQLite, Render",
            "description": "Multi-portal e-waste management platform featuring dedicated workflows for Sellers, Inspectors, and Administrators.",
            "badge": "Live on Render",
            "link": "https://eco-web-py.onrender.com"
        },
        {
            "title": "Edu AI Tutor",
            "tech": "Python, Flask, Gunicorn, SQLite, Render",
            "description": "Web portal with automated exam proctoring (tab-switch and copy-paste detection), AI tutor dashboards, and parent reporting.",
            "badge": "Live on Render",
            "link": "https://edu-ai-tutor.onrender.com"
        },
        {
            "title": "Enterprise Job & Coding Portal",
            "tech": "FastAPI, SQLite, HTML, CSS, DSA",
            "description": "Job portal featuring an AI-assisted resume matcher and a multi-language coding quiz engine across 10+ languages.",
            "badge": "FastAPI",
            "link": "#"
        },
        {
            "title": "Relax Spa — Home Service Booking",
            "tech": "Python, Flask, HTML, CSS, SQLite, UI/UX",
            "description": "Booking platform for home massage and wellness sessions with user authentication, service packages, and animated UI.",
            "badge": "Web App",
            "link": "#"
        }
    ],
    "services": [
        {
            "title": "Full-Stack Python Web Development",
            "details": "Custom web portals, REST APIs, SQLite/SQL schemas, UI/UX layouts, and Render/AWS deployments using Flask or FastAPI."
        },
        {
            "title": "Scriptwriting & Ghostwriting",
            "details": "Engaging YouTube/podcast scripts, executive thought-leadership pieces, and 1,500–3,000 word researched technical articles."
        }
    ]
}


@app.route("/", methods=["GET", "POST"])
def home():
    message_sent = False
    if request.method == "POST":
        sender_name = (request.form.get("name") or "").strip()
        sender_email = (request.form.get("email") or "").strip()
        sender_phone = (request.form.get("phone") or "").strip()
        sender_location = (request.form.get("location") or "").strip()
        message = (request.form.get("message") or "").strip()
        if sender_name and sender_email and message:
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute(
                    "INSERT INTO messages (name, email, phone, location, message) VALUES (?, ?, ?, ?, ?)",
                    (sender_name, sender_email, sender_phone, sender_location, message),
                )
                conn.commit()
            print(f"Saved inquiry from {sender_name} ({sender_email}, {sender_phone}, {sender_location}): {message}")
        return redirect(url_for("home", sent="1") + "#contact")

    if request.args.get("sent") == "1":
        message_sent = True

    return render_template("index.html", data=PORTFOLIO_DATA, message_sent=message_sent)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    next_url = request.args.get("next") or url_for("view_messages")

    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        next_url = request.form.get("next") or url_for("view_messages")

        if check_auth(username, password):
            session.clear()
            session["inbox_authenticated"] = True
            return redirect(next_url)
        error = "Invalid username or password."

    return render_template("login.html", data=PORTFOLIO_DATA, error=error, next_url=next_url)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/messages")
@login_required
def view_messages():
    # Require a fresh login every time /messages is opened
    session.pop("inbox_authenticated", None)
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT id, name, email, phone, location, message, created_at FROM messages ORDER BY id DESC"
        ).fetchall()
    return render_template("messages.html", data=PORTFOLIO_DATA, messages=rows)


@app.route("/messages/delete/<int:msg_id>", methods=["POST"])
@login_required
def delete_message(msg_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM messages WHERE id = ?", (msg_id,))
        conn.commit()
    session.pop("inbox_authenticated", None)
    return redirect(url_for("view_messages"))


init_db()

if __name__ == "__main__":
    app.run(debug=True)
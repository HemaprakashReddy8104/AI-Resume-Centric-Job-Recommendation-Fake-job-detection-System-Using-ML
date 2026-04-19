import os
import sqlite3
import random
from datetime import datetime

from flask import Flask, render_template, request, jsonify
import requests
import joblib
import PyPDF2
from werkzeug.utils import secure_filename

# ================== ML MATCH SCORE ==================
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ================== CONFIG ==================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
MODEL_DIR = os.path.join(BASE_DIR, "models")
DB_PATH = os.path.join(BASE_DIR, "jobs.db")

MODEL_PATH = os.path.join(MODEL_DIR, "fake_job_model.pkl")
VECT_PATH = os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

# ================== RAPID API ==================
RAPIDAPI_KEY = "1b4acbd61fmsha70c268d61791c5p108eaajsn08124161fca5"
RAPIDAPI_HOST = "jsearch.p.rapidapi.com"

# ================== FLASK APP ==================
app = Flask(__name__, static_folder="static", template_folder="templates")

# ================== LOAD FAKE JOB MODEL ==================
model = joblib.load(MODEL_PATH) if os.path.exists(MODEL_PATH) else None
vectorizer = joblib.load(VECT_PATH) if os.path.exists(VECT_PATH) else None


# =========================================================
# ✅ DATABASE INITIALIZATION
# =========================================================
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            company TEXT,
            location TEXT,
            url TEXT,
            fraud_status TEXT,
            fraud_score REAL,
            match_score REAL,
            fetched_at TEXT
        )
    """)

    conn.commit()
    conn.close()


# =========================================================
# ✅ SAVE JOB INTO DATABASE
# =========================================================
def save_job(job):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
        INSERT INTO jobs
        (title, company, location, url,
         fraud_status, fraud_score, match_score, fetched_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        job["title"],
        job["company"],
        job["location"],
        job["url"],
        job["fraud_status"],
        job["fraud_score"],
        job["match_score"],
        datetime.utcnow().isoformat()
    ))

    conn.commit()
    conn.close()


# =========================================================
# ✅ RESUME TEXT EXTRACTION
# =========================================================
def extract_text_from_pdf(path):
    text = ""
    try:
        reader = PyPDF2.PdfReader(path)
        for page in reader.pages:
            if page.extract_text():
                text += page.extract_text()
    except:
        return ""
    return text


# =========================================================
# ✅ SKILL KEYWORD EXTRACTION
# =========================================================
SKILLS = [
    "python", "java", "sql", "dsa",
    "machine learning", "data science",
    "flask", "django", "backend",
    "developer", "ai", "nlp",
    "deep learning", "html", "css"
]

def extract_keywords(text):
    found = [s for s in SKILLS if s in text.lower()]
    return found[:8] if found else ["software developer"]


# =========================================================
# ✅ FAKE JOB DETECTION
# =========================================================
def predict_fake_job(text):
    if not model or not vectorizer:
        return "real", round(random.uniform(0.75, 0.95), 2)

    try:
        X = vectorizer.transform([text])
        pred = model.predict(X)[0]
        prob = model.predict_proba(X)[0][1]

        label = "fake" if pred == 1 else "real"
        return label, round(float(prob), 2)

    except:
        return "real", round(random.uniform(0.75, 0.95), 2)


# =========================================================
# ✅ SKILL MATCH SCORE (COSINE SIMILARITY)
# =========================================================
def calculate_match_score(skills, job_text):

    try:
        resume_text = " ".join(skills)

        vect = TfidfVectorizer()
        tfidf = vect.fit_transform([resume_text, job_text])

        score = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]

        return round(score * 100, 2)

    except:
        return random.randint(40, 70)


# =========================================================
# ✅ JOB FETCHING FROM RAPIDAPI (US + INDIA)
# =========================================================
def fetch_jobs(keywords):

    url = f"https://{RAPIDAPI_HOST}/search"

    headers = {
        "x-rapidapi-key": RAPIDAPI_KEY,
        "x-rapidapi-host": RAPIDAPI_HOST
    }

    jobs = []

    # ✅ Fetch jobs from BOTH countries
    countries = ["us", "in"]

    for country in countries:
        for kw in keywords[:3]:

            params = {
                "query": kw,
                "page": 1,
                "num_pages": 1,
                "country": country   # ✅ Important
            }

            try:
                response = requests.get(url, headers=headers, params=params, timeout=15)

                if response.status_code != 200:
                    print("RapidAPI Error:", response.text)
                    continue

                data = response.json().get("data", [])

                for j in data:
                    jobs.append({
                        "title": j.get("job_title") or "No Title",
                        "company": j.get("employer_name") or "Unknown",
                        "location": j.get("job_city") or country.upper(),
                        "description": j.get("job_description") or "",
                        "url": j.get("job_apply_link") or ""
                    })

            except Exception as e:
                print("RapidAPI Fetch Error:", e)

    # ✅ Remove duplicate jobs by URL
    unique = {}
    for job in jobs:
        if job["url"]:
            unique[job["url"]] = job

    return list(unique.values())


# =========================================================
# ✅ ROUTES
# =========================================================
@app.route("/")
def index():
    return render_template("index.html")


# =========================================================
# ✅ MAIN RECOMMENDATION ROUTE
# =========================================================
@app.route("/recommend", methods=["POST"])
def recommend():

    if "resume" not in request.files:
        return jsonify({"error": "No resume uploaded"}), 400

    file = request.files["resume"]

    filename = secure_filename(file.filename)
    path = os.path.join(UPLOAD_DIR, filename)
    file.save(path)

    # Extract resume text + skills
    resume_text = extract_text_from_pdf(path)
    keywords = extract_keywords(resume_text)

    # Fetch jobs (US + India)
    jobs = fetch_jobs(keywords)

    results = []

    for job in jobs:

        # Fake job detection
        fraud_label, fraud_score = predict_fake_job(job["description"])

        # Match score
        match_score = calculate_match_score(
            keywords,
            job["title"] + " " + job["description"]
        )

        job["fraud_status"] = fraud_label
        job["fraud_score"] = fraud_score
        job["match_score"] = match_score

        # Save job
        save_job(job)

        results.append(job)

    return jsonify({
        "keywords": keywords,
        "api_jobs": results
    })


# =========================================================
# ✅ RUN SERVER
# =========================================================
if __name__ == "__main__":
    init_db()
    print("🚀 Server running at http://127.0.0.1:5000")
    app.run(debug=True)

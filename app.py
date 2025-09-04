
from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
from sqlite3 import Connection
from contextlib import closing
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import threading
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "jobs.db")

app = Flask(__name__)
CORS(app)

def get_db() -> Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with closing(get_db()) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            company TEXT,
            location TEXT,
            description TEXT,
            url TEXT
        );
        """)
        db.commit()

# Initialize DB in background thread to avoid blocking imports
threading.Thread(target=init_db).start()

@app.route('/api/jobs', methods=['GET'])
def list_jobs():
    q = request.args.get('q','')
    conn = get_db()
    cur = conn.cursor()
    if q:
        cur.execute("SELECT * FROM jobs WHERE title LIKE ? OR description LIKE ?", (f'%{q}%', f'%{q}%'))
    else:
        cur.execute("SELECT * FROM jobs")
    rows = cur.fetchall()
    jobs = [dict(r) for r in rows]
    conn.close()
    return jsonify(jobs)

@app.route('/api/jobs', methods=['POST'])
def add_job():
    payload = request.json or {}
    title = payload.get('title','')
    company = payload.get('company','')
    location = payload.get('location','')
    description = payload.get('description','')
    url = payload.get('url','')
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO jobs (title, company, location, description, url) VALUES (?,?,?,?,?)", (title, company, location, description, url))
    conn.commit()
    job_id = cur.lastrowid
    conn.close()
    return jsonify({'id': job_id}), 201

@app.route('/api/match', methods=['POST'])
def match_resume():
    data = request.json or {}
    resume_text = data.get('resume_text','')
    top_k = int(data.get('top_k', 5))
    if not resume_text:
        return jsonify({'error':'resume_text is required'}), 400

    # fetch jobs
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, title, company, description, url FROM jobs")
    rows = cur.fetchall()
    jobs = [dict(r) for r in rows]
    conn.close()
    if not jobs:
        return jsonify({'matches': []})

    # prepare documents: job title + description
    docs = [ (str(j['id']), (j['title'] or '') + ' ' + (j['description'] or '')) for j in jobs ]
    ids = [d[0] for d in docs]
    texts = [d[1] for d in docs]

    # vectorize
    vectorizer = TfidfVectorizer(stop_words='english', max_df=0.85)
    X = vectorizer.fit_transform(texts + [resume_text])
    resume_vec = X[-1]
    job_vecs = X[:-1]

    sims = cosine_similarity(resume_vec, job_vecs)[0]
    ranked = sorted(zip(ids, sims), key=lambda x: x[1], reverse=True)[:top_k]
    results = []
    for id_, score in ranked:
        idx = ids.index(id_)
        job = jobs[idx]
        results.append({'id': job['id'], 'title': job['title'], 'company': job['company'], 'url': job['url'], 'score': float(round(score, 4))})
    return jsonify({'matches': results})

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status':'ok'})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)

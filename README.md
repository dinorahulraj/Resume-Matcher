
# Resume Matcher (Flask + TF-IDF)

A minimal Resume Matcher scaffold that stores job postings in SQLite and provides a Flask REST API to list jobs and match a resume text to jobs using TF-IDF + cosine similarity.

## Quickstart

1. Create virtualenv and install deps
```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. Start the app
```bash
python app.py
```

3. Add jobs (curl example):
```bash
curl -X POST http://localhost:5000/api/jobs -H "Content-Type: application/json" -d '{"title":"Python Developer","company":"Acme","location":"Remote","description":"Flask, SQL experience","url":"https://example.com/job"}'
```

4. Match a resume
```bash
curl -X POST http://localhost:5000/api/match -H "Content-Type: application/json" -d '{"resume_text":"Experienced Flask developer with SQL and Python","top_k":5}'
```

## Notes
- This scaffold uses TF-IDF which works well for small-to-medium datasets. For production or semantic matching, consider embeddings (e.g., sentence-transformers) or BM25.
- For real scraping, respect terms of service and robots.txt. Use official job APIs where available.

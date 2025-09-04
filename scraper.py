
# Simple example scraper that inserts fake jobs or scrapes simple HTML pages.
# WARNING: For real scraping, respect robots.txt and site terms; use official APIs when possible.
import requests, sqlite3, os, time
from bs4 import BeautifulSoup

DB_PATH = os.path.join(os.path.dirname(__file__), "jobs.db")

def insert_job(title, company, location, description, url):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("INSERT INTO jobs (title, company, location, description, url) VALUES (?,?,?,?,?)", (title, company, location, description, url))
    conn.commit()
    conn.close()

def add_sample_jobs():
    sample = [
        ('Python Backend Developer', 'Acme Corp', 'Remote', 'Looking for Python developer with Flask and SQL experience.', 'https://example.com/job1'),
        ('Machine Learning Engineer', 'DataLab', 'New York', 'Experience with scikit-learn, NLP, and data pipelines.', 'https://example.com/job2'),
        ('Software Engineer', 'Techify', 'San Francisco', 'Full-stack engineer familiar with React and REST APIs.', 'https://example.com/job3')
    ]
    for s in sample:
        insert_job(*s)

if __name__ == '__main__':
    add_sample_jobs()
    print('Inserted sample jobs.')

# RUN & SETUP

1. Create a python venv and install requirements:

python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

2. Set up PostgreSQL and Redis, then populate .env with connection strings.
3. Initialize DB:
   from app.database import Base, engine
   Base.metadata.create_all(bind=engine)

4. Run uvicorn:
   uvicorn app.main:app --reload

5. Start Redis and a Celery worker:
   celery -A app.tasks.celery_app worker --loglevel=info

6. Test the ingest endpoint (example):
   curl -X POST "http://localhost:8000/ingest" -H "Content-Type: application/json" -d @sample_data/sample1.json

Notes & next steps
- This repo provides a starting point. For production, add Alembic migrations, more robust normalization (names, addresses), phonetic keys, a better scoring function, and unit


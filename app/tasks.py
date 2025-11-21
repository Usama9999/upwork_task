from celery import Celery
import os
from dotenv import load_dotenv
from .database import SessionLocal
from . import crud, models

load_dotenv()
CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL')
CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND')

celery_app = Celery('tasks', broker=CELERY_BROKER_URL, backend=CELERY_RESULT_BACKEND)

@celery_app.task(bind=True, max_retries=3)
def process_raw(self, raw_id: int):
    db = SessionLocal()
    try:
        raw = db.query(models.RawData).filter(models.RawData.id == raw_id).first()
        if not raw:
            return {'error': 'raw not found'}
        payload = raw.payload
        # expect payload to have list of persons or a single person
        persons = []
        if isinstance(payload, dict) and payload.get('persons'):
            persons = payload.get('persons')
        elif isinstance(payload, list):
            persons = payload
        elif isinstance(payload, dict):
            # try to detect a person-like structure
            persons = [payload]

        processed = 0
        for person in persons:
            person_rec, created = crud.simple_dedup_and_insert_person(db, person)
            # attach source
            src = models.Source(person_id=person_rec.id, raw_data_id=raw.id, source_type=raw.source)
            db.add(src)
            processed += 1
        db.commit()
        return {'processed': processed}
    except Exception as exc:
        self.retry(exc=exc, countdown=5)
    finally:
        db.close()

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from . import database, models, schemas, crud
from .database import SessionLocal, engine
from .tasks import process_raw
import uvicorn

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title='Genealogy Processing Engine')

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post('/ingest', response_model=schemas.IngestResponse)
def ingest(payload: schemas.RawPayload, db: Session = Depends(get_db)):
    raw = crud.insert_raw(db, source=payload.source, payload=payload.payload)
    # queue background job
    process_raw.delay(raw.id)
    return {'raw_id': raw.id, 'processed_person_count': 0}

@app.get('/leads', response_model=list[schemas.PersonOut])
def get_leads(limit: int = 100, db: Session = Depends(get_db)):
    people = db.query(models.Person).limit(limit).all()
    out = []
    for p in people:
        born_in_germany = False
        if p.birth_place and 'germ' in (p.birth_place or '').lower():
            born_in_germany = True
        out.append(schemas.PersonOut(id=p.id, full_name=p.full_name, last_known_address=p.last_known_address, born_in_germany=born_in_germany))
    return out

@app.get('/person/{person_id}', response_model=schemas.PersonOut)
def get_person(person_id: int, db: Session = Depends(get_db)):
    p = db.query(models.Person).filter(models.Person.id == person_id).first()
    if not p:
        raise HTTPException(status_code=404, detail='Person not found')
    born_in_germany = False
    if p.birth_place and 'germ' in (p.birth_place or '').lower():
        born_in_germany = True
    return schemas.PersonOut(id=p.id, full_name=p.full_name, last_known_address=p.last_known_address, born_in_germany=born_in_germany)

if __name__ == '__main__':
    uvicorn.run('app.main:app', host='0.0.0.0', port=8000, reload=True)
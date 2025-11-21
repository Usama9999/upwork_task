from sqlalchemy.orm import Session
from . import models
from rapidfuzz import fuzz
import re

NORMALIZE_RE = re.compile(r"[^a-z0-9]", re.I)

def normalize_name(name: str) -> str:
    if not name:
        return ''
    return NORMALIZE_RE.sub('', name).lower()


def build_full_name(first, last):
    parts = []
    if first:
        parts.append(first.strip())
    if last:
        parts.append(last.strip())
    return ' '.join(parts) or ''


def insert_raw(db: Session, source: str, payload: dict):
    raw = models.RawData(source=source, payload=payload)
    db.add(raw)
    db.commit()
    db.refresh(raw)
    return raw


def simple_dedup_and_insert_person(db: Session, person_data: dict):
    """
    Very simple dedup: block by last name normalized and birth year bucket.
    Use rapidfuzz partial_ratio on full names.
    """
    first = person_data.get('first_name') or person_data.get('given')
    last = person_data.get('last_name') or person_data.get('surname')
    full_name = build_full_name(first, last)
    birth_date = person_data.get('birth_date')

    norm_last = normalize_name(last or '')

    candidates = db.query(models.Person).filter(models.Person.last_name.ilike(f"%{last}%")).all()

    # compare with candidates
    for cand in candidates:
        score = 0
        if cand.full_name and full_name:
            score = fuzz.partial_ratio(cand.full_name.lower(), full_name.lower())
        # consider birth date exact match heuristic
        date_score = 0
        if cand.birth_date and birth_date and cand.birth_date == birth_date:
            date_score = 20
        total = score + date_score
        if total >= 85:
            # treat as same person -> update last known address if missing
            if person_data.get('last_known_address'):
                cand.last_known_address = person_data.get('last_known_address')
            db.add(cand)
            db.commit()
            db.refresh(cand)
            return cand, False

    # otherwise insert new person
    p = models.Person(
        first_name=first,
        last_name=last,
        full_name=full_name or 'Unknown',
        birth_date=birth_date,
        birth_place=person_data.get('birth_place'),
        last_known_address=person_data.get('last_known_address')
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return p, True
from pydantic import BaseModel
from typing import Optional, Any, List

class RawPayload(BaseModel):
    source: Optional[str]
    payload: Any

class IngestResponse(BaseModel):
    raw_id: int
    processed_person_count: int

class PersonOut(BaseModel):
    id: int
    full_name: str
    last_known_address: Optional[str]
    born_in_germany: bool

    class Config:
        orm_mode = True
from sqlalchemy import Column, Integer, String, Date, Text, ForeignKey, JSON, Boolean, DateTime
from sqlalchemy.orm import relationship
from .database import Base
import datetime

class RawData(Base):
    __tablename__ = 'raw_data'
    id = Column(Integer, primary_key=True)
    source = Column(String, nullable=True)
    payload = Column(JSON, nullable=False)
    ingested_at = Column(DateTime, default=datetime.datetime.utcnow)

class Person(Base):
    __tablename__ = 'persons'
    id = Column(Integer, primary_key=True)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    full_name = Column(String, nullable=False, index=True)
    birth_date = Column(String, nullable=True)
    birth_place = Column(String, nullable=True)
    last_known_address = Column(String, nullable=True)
    canonical = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    sources = relationship('Source', back_populates='person')
    relationships = relationship('Relationship', back_populates='person')

class Source(Base):
    __tablename__ = 'sources'
    id = Column(Integer, primary_key=True)
    person_id = Column(Integer, ForeignKey('persons.id'), nullable=False)
    raw_data_id = Column(Integer, ForeignKey('raw_data.id'), nullable=True)
    source_type = Column(String, nullable=True)
    confidence = Column(Integer, default=100)

    person = relationship('Person', back_populates='sources')

class Relationship(Base):
    __tablename__ = 'relationships'
    id = Column(Integer, primary_key=True)
    person_id = Column(Integer, ForeignKey('persons.id'), nullable=False)
    related_person_id = Column(Integer, nullable=False)
    relationship_type = Column(String, nullable=False)  # parent, child, spouse

    person = relationship('Person', back_populates='relationships')

class ProcessingJob(Base):
    __tablename__ = 'processing_jobs'
    id = Column(Integer, primary_key=True)
    status = Column(String, default='pending')
    details = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
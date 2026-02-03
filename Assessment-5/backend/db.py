from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

engine = create_engine("sqlite:///healthcare.db", echo=False)
Base = declarative_base()
Session = sessionmaker(bind=engine)

class Patient(Base):
    __tablename__ = "patients"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)
    age = Column(Integer)
    condition = Column(String)
    insurance = Column(String)  
    medication = Column(String) 

class QueryLog(Base):
    __tablename__ = "query_logs"
    id = Column(Integer, primary_key=True)
    patient_name = Column(String)
    question = Column(Text)
    answer = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(engine)

def get_patient(name):
    session = Session()
    return session.query(Patient).filter_by(name=name).first()

def save_log(name, question, answer):
    session = Session()
    log = QueryLog(
        patient_name=name,
        question=question,
        answer=answer
    )
    session.add(log)
    session.commit()

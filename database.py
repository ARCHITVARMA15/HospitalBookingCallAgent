import datetime as dt 

from sqlalchemy import Boolean, Column, Integer, String, DateTime,create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DATABASE_URL = "sqlite:///./appointments_db.db"

engine = create_engine(DATABASE_URL,connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class Appointment(Base):
    __tablename__ = "appointments"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_name = Column(String, index=True)
    reason = Column(String, index=True)
    start_time = Column(DateTime)
    canceled = Column(Boolean, default=False)
    created_at = Column(DateTime, default=dt.datetime.utcnow)
    
 



def init_db()->None:
    Base.metadata.create_all(bind=engine)


def get_db():
    db:Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()



#init_db()
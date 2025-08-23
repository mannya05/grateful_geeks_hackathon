from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

DATABASE_URL="postgresql://postgres:IMnj734204@localhost:5432/p_rehab"
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
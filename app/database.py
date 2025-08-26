from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from .config import DATABASE_URL
engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
def init_db():
    with engine.begin() as conn:
        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS hits(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            token TEXT,
            campaign TEXT,
            vehicle TEXT,
            ip TEXT,
            asn TEXT,
            country TEXT,
            city TEXT,
            user_agent TEXT,
            cookie_id TEXT,
            device_fp TEXT,
            geo_user_lat REAL,
            geo_user_lng REAL,
            geo_ip_lat REAL,
            geo_ip_lng REAL,
            verdict TEXT,
            score INTEGER
        );
        """))

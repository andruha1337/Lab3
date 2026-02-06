from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

DB_DRIVER = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
DB_SERVER = os.getenv("DB_SERVER", "localhost")
DB_DATABASE = os.getenv("DB_DATABASE", "Shop")
DB_UID = os.getenv("DB_UID")
DB_PWD = os.getenv("DB_PWD")
TRUSTED_CONNECTION = os.getenv("TRUSTED_CONNECTION", "yes")


if TRUSTED_CONNECTION.lower() == "yes":
    SQLALCHEMY_DATABASE_URL = f"mssql+pyodbc://{DB_SERVER}/{DB_DATABASE}?driver={DB_DRIVER}&trusted_connection=yes"
else:
    SQLALCHEMY_DATABASE_URL = f"mssql+pyodbc://{DB_UID}:{DB_PWD}@{DB_SERVER}/{DB_DATABASE}?driver={DB_DRIVER}"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

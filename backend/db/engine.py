from pathlib import Path
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine

PATH_TO_ENV = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(PATH_TO_ENV)

SQLITE_URI = os.getenv("SQLITE_URI","")

ENGINE = create_engine(SQLITE_URI, echo=True)


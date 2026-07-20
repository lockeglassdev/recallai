from motor.motor_asyncio import AsyncIOMotorClient
from pathlib import Path
import os
from dotenv import load_dotenv

PATH_TO_ENV = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(PATH_TO_ENV)

MONGO_URI = os.getenv("MONGO_URI","")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME","")

mongo_client = AsyncIOMotorClient(MONGO_URI)
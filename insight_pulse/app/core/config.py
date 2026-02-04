import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("postgresql+asyncpg://postgres:keerthi%4006@localhost:5432/postgres")

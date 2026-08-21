from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT DATABASE();"))
        print("MySQL connected successfully!")
        print("Connected database:", result.scalar())

except Exception as e:
    print("Connection failed!")
    print(e)
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME")

class Database:
    client: AsyncIOMotorClient = None
    db = None

db = Database()

async def connect_to_mongo():
    db.client = AsyncIOMotorClient(MONGO_URI)
    db.db = db.client[DATABASE_NAME]
    await db.db.users.create_index("email", unique=True)
    print("Connected to MongoDB Atlas!")

async def close_mongo_connection():
    if db.client:
        db.client.close()
        print("Closed MongoDB connection!")

def get_database():
    return db.db
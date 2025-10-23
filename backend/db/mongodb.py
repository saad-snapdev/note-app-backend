from motor.motor_asyncio import AsyncIOMotorClient
from core.config import settings

class Database:
    client: AsyncIOMotorClient = None

db = Database()

async def get_database() -> AsyncIOMotorClient:
    return db.client["NotesDB"]

async def connect_to_mongo():
    db.client = AsyncIOMotorClient(settings.MONGODB_URL)

async def close_mongo_connection():
    db.client.close()

async def ping_mongodb():
    if db.client is None:
        raise Exception("Database client not initialized.")
    try:
        await db.client.admin.command('ping')
        return {"status": "MongoDB connection is healthy"}
    except Exception as e:
        return {"status": f"MongoDB connection failed: {e}"}
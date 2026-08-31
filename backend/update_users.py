import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

async def main():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["skill_gap_platform"]
    result = await db.users.update_many(
        {"profile_setup_completed": {"$exists": False}},
        {"$set": {"profile_setup_completed": True}}
    )
    print(f"Updated {result.modified_count} old users.")
    
asyncio.run(main())

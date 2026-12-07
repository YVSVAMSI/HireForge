from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from datetime import datetime
from app.services.database import get_database
from app.dependencies import get_current_user

router = APIRouter()


@router.get("/notifications")
async def list_notifications(current_user: dict = Depends(get_current_user)):
    """Return the authenticated user's notifications sorted newest-first + unread count."""
    db = await get_database()
    user_id = current_user["id"]

    items = []
    async for doc in db.database.notifications.find({"user_id": user_id}).sort("created_at", -1):
        created_at = doc.get("created_at")
        items.append({
            "id": str(doc["_id"]),
            "user_id": doc["user_id"],
            "type": doc.get("type", "info"),
            "title": doc.get("title", ""),
            "message": doc.get("message", ""),
            "metadata": doc.get("metadata", {}),
            "read": bool(doc.get("read", False)),
            "created_at": created_at.isoformat() if hasattr(created_at, "isoformat") else created_at,
        })

    unread_count = await db.database.notifications.count_documents({"user_id": user_id, "read": False})
    return {
        "notifications": items,
        "unread_count": unread_count,
    }


@router.patch("/notifications/{notification_id}/read")
async def mark_notification_as_read(
    notification_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Mark a notification as read, scoped to the current user."""
    db = await get_database()
    user_id = current_user["id"]

    try:
        oid = ObjectId(notification_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Notification not found")

    result = await db.database.notifications.update_one(
        {"_id": oid, "user_id": user_id},
        {"$set": {"read": True, "read_at": datetime.utcnow()}},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Notification not found")

    return {"status": "success", "id": notification_id, "read": True}

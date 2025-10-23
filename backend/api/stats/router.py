from fastapi import APIRouter, Depends
from datetime import datetime, timedelta
from ..dependencies import get_current_username
from db.mongodb import get_database

router = APIRouter()

@router.get("/")
async def get_stats(
    db=Depends(get_database),
    current_user: str = Depends(get_current_username),
):
    """Get dashboard statistics for the current user"""
    
    # Count total notes
    total_notes = await db.notes.count_documents({"owner": current_user})
    
    # Count pinned notes
    pinned_notes = await db.notes.count_documents({"owner": current_user, "isPinned": True})
    
    # Count total events
    total_events = await db.calendar_events.count_documents({"owner": current_user})
    
    # Count upcoming events (next 7 days)
    today = datetime.utcnow()
    next_week = today + timedelta(days=7)
    upcoming_events = await db.calendar_events.count_documents({
        "owner": current_user,
        "start": {"$gte": today, "$lte": next_week}
    })
    
    # Get note categories distribution
    notes = await db.notes.find({"owner": current_user}, {"category": 1}).to_list(1000)
    categories = {}
    for note in notes:
        cat = note.get("category", "general")
        categories[cat] = categories.get(cat, 0) + 1
    
    return {
        "totalNotes": total_notes,
        "pinnedNotes": pinned_notes,
        "totalEvents": total_events,
        "upcomingEvents": upcoming_events,
        "categoriesDistribution": categories,
    }

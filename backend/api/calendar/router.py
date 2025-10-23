from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from bson import ObjectId
from ..dependencies import get_current_username

from db.mongodb import get_database
from models.calendar import CalendarEvent, CalendarEventCreate, CalendarEventUpdate, CalendarEventInDB

router = APIRouter()

@router.get("/", response_model=List[CalendarEventInDB], response_model_by_alias=False)
async def get_all_calendar_events(db=Depends(get_database), current_user: str = Depends(get_current_username)):
    events = await db.calendar_events.find({"owner": current_user}).to_list(1000)
    if not events:
        return []
    return [CalendarEventInDB.from_mongo(event) for event in events]

@router.post("/", response_model=CalendarEventInDB, response_model_by_alias=False)
async def create_calendar_event(event: CalendarEventCreate, db=Depends(get_database), current_user: str = Depends(get_current_username)):
    event_dict = event.model_dump()
    event_dict["owner"] = current_user
    result = await db.calendar_events.insert_one(event_dict)
    created_event = await db.calendar_events.find_one({"_id": result.inserted_id})
    return CalendarEventInDB.from_mongo(created_event)

@router.put("/{event_id}", response_model=CalendarEventInDB, response_model_by_alias=False)
async def update_calendar_event(event_id: str, event: CalendarEventUpdate, db=Depends(get_database), current_user: str = Depends(get_current_username)):
    if not ObjectId.is_valid(event_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid event ID")

    event_update = {k: v for k, v in event.model_dump().items() if v is not None}

    if len(event_update) >= 1:
        update_result = await db.calendar_events.update_one(
            {"_id": ObjectId(event_id)}, {"$set": event_update}
        )

        if update_result.modified_count == 1:
            if (
                updated_event := await db.calendar_events.find_one({"_id": ObjectId(event_id)})
            ) is not None:
                return CalendarEventInDB.from_mongo(updated_event)

    if (
        existing_event := await db.calendar_events.find_one({"_id": ObjectId(event_id)})
    ) is not None:
        return CalendarEventInDB.from_mongo(existing_event)

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Event with ID {event_id} not found")

@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_calendar_event(event_id: str, db=Depends(get_database), current_user: str = Depends(get_current_username)):
    if not ObjectId.is_valid(event_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid event ID")

    delete_result = await db.calendar_events.delete_one({"_id": ObjectId(event_id)})

    if delete_result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Event with ID {event_id} not found")
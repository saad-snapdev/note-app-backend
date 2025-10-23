from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from bson import ObjectId

from ..dependencies import get_current_username
from models.note import NoteCreate, NoteUpdate, NoteInDB
from db.mongodb import get_database
from motor.motor_asyncio import AsyncIOMotorClient

router = APIRouter()

@router.post("/", response_model=NoteInDB, response_model_by_alias=False)
async def create_note(
    note: NoteCreate,
    db: AsyncIOMotorClient = Depends(get_database),
    current_user: str = Depends(get_current_username),
):
    note_data = note.model_dump()
    note_data["owner"] = current_user
    result = await db.notes.insert_one(note_data)
    created_note = await db.notes.find_one({"_id": result.inserted_id})
    return NoteInDB.from_mongo(created_note)

@router.get("/", response_model=List[NoteInDB], response_model_by_alias=False)
async def get_notes(
    db: AsyncIOMotorClient = Depends(get_database),
    current_user: str = Depends(get_current_username),
):
    notes = await db.notes.find({"owner": current_user}).to_list(100)
    return [NoteInDB.from_mongo(note) for note in notes]

@router.put("/{note_id}", response_model=NoteInDB, response_model_by_alias=False)
async def update_note(
    note_id: str,
    note: NoteUpdate,
    db: AsyncIOMotorClient = Depends(get_database),
):
    if not ObjectId.is_valid(note_id):
        raise HTTPException(status_code=400, detail="Invalid note ID")

    existing_note = await db.notes.find_one({"_id": ObjectId(note_id)})
    if existing_note is None:
        raise HTTPException(status_code=404, detail="Note not found")

    update_data = note.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")

    await db.notes.update_one({"_id": ObjectId(note_id)}, {"$set": update_data})
    updated_note = await db.notes.find_one({"_id": ObjectId(note_id)})
    return NoteInDB.from_mongo(updated_note)

@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(
    note_id: str,
    db: AsyncIOMotorClient = Depends(get_database),
):
    if not ObjectId.is_valid(note_id):
        raise HTTPException(status_code=400, detail="Invalid note ID")

    delete_result = await db.notes.delete_one({"_id": ObjectId(note_id)})

    if delete_result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Note not found")
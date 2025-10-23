from pydantic import BaseModel, Field, computed_field, ConfigDict, field_serializer
from typing import Optional, Any
from bson import ObjectId
from datetime import datetime

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v, _):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")
        return field_schema

class NoteBase(BaseModel):
    title: str
    content: str
    type: str = "card"  # 'page' or 'card'
    category: Optional[str] = "general"  # Category/tag for organization
    color: Optional[str] = "default"  # Color theme for the note
    isPinned: bool = False  # Pin important notes to top

class NoteCreate(NoteBase):
    pass

class NoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    type: Optional[str] = None
    category: Optional[str] = None
    color: Optional[str] = None
    isPinned: Optional[bool] = None

class NoteInDB(NoteBase):
    id: str = Field(alias="_id")
    owner: str

    @computed_field
    @property
    def createdAt(self) -> str:
        if isinstance(self.id, str):
            return ObjectId(self.id).generation_time.isoformat()
        return self.id.generation_time.isoformat()

    @computed_field
    @property
    def updatedAt(self) -> str:
        if isinstance(self.id, str):
            return ObjectId(self.id).generation_time.isoformat()
        return self.id.generation_time.isoformat()

    model_config = ConfigDict(
        json_encoders={ObjectId: str},
        arbitrary_types_allowed=True,
        populate_by_name=True,
        json_schema_extra={
            "example": {
                "id": "507f1f77bcf86cd799439011",
                "title": "Sample Note",
                "content": "This is a sample note",
                "type": "card",
                "owner": "user123"
            }
        }
    )
    
    @field_serializer('id')
    def serialize_id(self, value: Any, _info):
        """Ensure id is always serialized as a string"""
        return str(value)
    
    @classmethod
    def from_mongo(cls, data: dict):
        """Convert MongoDB document to Pydantic model"""
        if data.get("_id"):
            data["_id"] = str(data["_id"])
        return cls(**data)
from pydantic import BaseModel, Field, ConfigDict, field_serializer
from typing import Optional, Any
from datetime import datetime
from bson import ObjectId

class CalendarEvent(BaseModel):
    title: str
    start: datetime
    end: datetime
    description: Optional[str] = None
    time: Optional[str] = None

class CalendarEventCreate(CalendarEvent):
    pass

class CalendarEventUpdate(BaseModel):
    title: Optional[str] = None
    start: Optional[datetime] = None
    end: Optional[datetime] = None
    description: Optional[str] = None
    time: Optional[str] = None

class CalendarEventInDB(CalendarEvent):
    id: str = Field(alias="_id")
    owner: str

    model_config = ConfigDict(
        json_encoders={ObjectId: str},
        arbitrary_types_allowed=True,
        populate_by_name=True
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
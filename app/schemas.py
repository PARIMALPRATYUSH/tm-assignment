from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from .models import BookingStatus

class EventCreate(BaseModel):
    name: str = "Event"
    total_tickets: int

class EventResponse(BaseModel):
    id: int
    name: str
    total_tickets: int
    available_tickets: int
    created_at: datetime

    class Config:
        from_attributes = True

class BookingCreate(BaseModel):
    event_id: int
    user_id: str

class BookingResponse(BaseModel):
    id: int
    event_id: int
    user_id: str
    status: BookingStatus
    created_at: datetime

    class Config:
        from_attributes = True

class EventCreateRequest(BaseModel):
    name: str
    total_tickets: int

class BookingRequest(BaseModel):
    event_id: int
    user_id: str

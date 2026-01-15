from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from .database import engine, Base, get_db
from .schemas import EventCreateRequest, EventResponse, BookingRequest, BookingResponse
from . import service

app = FastAPI(title="Ticketing System API")

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

@app.post("/events", response_model=EventResponse)
def create_event(event: EventCreateRequest, db: Session = Depends(get_db)):
    return service.create_event(db, event)

@app.post("/bookings", response_model=BookingResponse)
def book_ticket(booking: BookingRequest, db: Session = Depends(get_db)):
    return service.book_ticket(db, booking)

@app.post("/bookings/{booking_id}/cancel")
def cancel_ticket(booking_id: int, db: Session = Depends(get_db)):
    return service.cancel_ticket(db, booking_id)

@app.get("/")
def root():
    return {"message": "Ticketing System API is running"}

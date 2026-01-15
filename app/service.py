from sqlalchemy.orm import Session
from sqlalchemy import select, func
from fastapi import HTTPException
from .models import Event, Booking, BookingStatus
from .schemas import EventCreateRequest, BookingRequest

def create_event(db: Session, event_data: EventCreateRequest):
    new_event = Event(
        name=event_data.name,
        total_tickets=event_data.total_tickets,
        available_tickets=event_data.total_tickets
    )
    db.add(new_event)
    db.commit()
    db.refresh(new_event)
    return new_event

def book_ticket(db: Session, booking_data: BookingRequest):
    try:
        count_query = select(func.count(Booking.id)).where(
            Booking.event_id == booking_data.event_id,
            Booking.user_id == booking_data.user_id,
            Booking.status == BookingStatus.CONFIRMED
        )
        tickets_booked = db.execute(count_query).scalar()
        
        if tickets_booked >= 2:
            raise HTTPException(status_code=400, detail="User cannot book more than 2 tickets for this event")
        
        stmt = select(Event).where(Event.id == booking_data.event_id).with_for_update()
        event = db.execute(stmt).scalar_one_or_none()
        
        if not event:
             raise HTTPException(status_code=404, detail="Event not found")
        
        if event.available_tickets <= 0:
             db.rollback()
             raise HTTPException(status_code=400, detail="No tickets available")
        
        event.available_tickets -= 1
        
        new_booking = Booking(
            event_id=booking_data.event_id,
            user_id=booking_data.user_id,
            status=BookingStatus.CONFIRMED
        )
        db.add(new_booking)
        
        db.commit()
        db.refresh(new_booking)
        return new_booking
        
    except Exception as e:
        db.rollback()
        raise e

def cancel_ticket(db: Session, booking_id: int):
    try:
        stmt = select(Booking).where(Booking.id == booking_id).with_for_update()
        booking = db.execute(stmt).scalar_one_or_none()
        
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")
            
        if booking.status == BookingStatus.CANCELLED:
             db.rollback()
             raise HTTPException(status_code=400, detail="Booking already cancelled")
        
        event_stmt = select(Event).where(Event.id == booking.event_id).with_for_update()
        event = db.execute(event_stmt).scalar_one_or_none()
        
        booking.status = BookingStatus.CANCELLED
        if event:
            event.available_tickets += 1
        
        db.commit()
        return {"message": "Booking cancelled successfully"}
    except Exception as e:
        db.rollback()
        raise e

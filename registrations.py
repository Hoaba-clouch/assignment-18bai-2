from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone

import crud, models, schemas
from database import get_db

router = APIRouter(
    prefix="/registrations",
    tags=["Registrations"]
)

@router.post("/", response_model=schemas.Registration, status_code=status.HTTP_201_CREATED)
def register_for_workshop(registration: schemas.RegistrationCreate, db: Session = Depends(get_db)):
    student = crud.get_student(db, student_id=registration.student_id)
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    if student.status == models.StudentStatus.INACTIVE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Student is inactive and cannot register")

    workshop = crud.get_workshop(db, workshop_id=registration.workshop_id)
    if not workshop:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workshop not found")
    
    if workshop.status != models.WorkshopStatus.OPEN:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Workshop is {workshop.status.value} and cannot be registered")
    
    if workshop.start_time < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Workshop has already started or passed")

    if workshop.current_participants >= workshop.maximum_participants:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Workshop has reached maximum participants")

    existing_registration = crud.get_registration_by_student_and_workshop(db, student_id=registration.student_id, workshop_id=registration.workshop_id)
    if existing_registration:
        if existing_registration.status == models.RegistrationStatus.REGISTERED:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Student already registered for this workshop")
        elif existing_registration.status == models.RegistrationStatus.CANCELLED:
            # Allow re-registration if previously cancelled for the same student/workshop pair
            # For this simple case, we'll re-register. A more complex system might ask for PUT to update status.
            # For now, let's treat it as a new successful registration if it was cancelled before.
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Student has a cancelled registration for this workshop. Cannot re-register via POST. Please use PUT to update registration if needed.")

    return crud.create_registration(db=db, registration=registration, student=student, workshop=workshop)

@router.delete("/{registration_id}", response_model=schemas.Registration)
def cancel_registration(registration_id: int, db: Session = Depends(get_db)):
    db_registration = crud.get_registration(db, registration_id=registration_id)
    if db_registration is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Registration not found")
    
    if db_registration.status == models.RegistrationStatus.CANCELLED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Registration is already cancelled")
    
    return crud.cancel_registration(db=db, registration=db_registration)

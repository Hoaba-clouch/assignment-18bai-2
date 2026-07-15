from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timezone

import crud, models, schemas
from database import get_db

router = APIRouter(
    prefix="/workshops",
    tags=["Workshops"]
)

@router.post("/", response_model=schemas.Workshop, status_code=status.HTTP_201_CREATED)
def create_workshop(workshop: schemas.WorkshopCreate, db: Session = Depends(get_db)):
    if workshop.start_time < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Start time cannot be in the past")
    return crud.create_workshop(db=db, workshop=workshop)

@router.get("/", response_model=List[schemas.Workshop])
def read_workshops(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    workshops = crud.get_workshops(db, skip=skip, limit=limit)
    return workshops

@router.get("/{workshop_id}", response_model=schemas.Workshop)
def read_workshop(workshop_id: int, db: Session = Depends(get_db)):
    db_workshop = crud.get_workshop(db, workshop_id=workshop_id)
    if db_workshop is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workshop not found")
    return db_workshop

@router.put("/{workshop_id}", response_model=schemas.Workshop)
def update_workshop_data(workshop_id: int, workshop_update: schemas.WorkshopUpdate, db: Session = Depends(get_db)):
    db_workshop = crud.get_workshop(db, workshop_id=workshop_id)
    if db_workshop is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workshop not found")
    
    if workshop_update.start_time and workshop_update.start_time < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Start time cannot be in the past")
    
    return crud.update_workshop(db=db, workshop_id=workshop_id, workshop_update=workshop_update)

@router.get("/{workshop_id}/students", response_model=List[schemas.Student])
def read_workshop_students(workshop_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    db_workshop = crud.get_workshop(db, workshop_id=workshop_id)
    if db_workshop is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workshop not found")
    
    students = crud.get_students_by_workshop_id(db, workshop_id=workshop_id, skip=skip, limit=limit)
    return students

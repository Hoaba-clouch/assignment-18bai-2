from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import exc
from typing import List

import crud, models, schemas
from database import get_db

router = APIRouter(
    prefix="/students",
    tags=["Students"]
)

@router.post("/", response_model=schemas.Student, status_code=status.HTTP_201_CREATED)
def create_student(student: schemas.StudentCreate, db: Session = Depends(get_db)):
    db_student_email = crud.get_student_by_email(db, email=student.email)
    if db_student_email:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
    db_student_code = crud.get_student_by_code(db, student_code=student.student_code)
    if db_student_code:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Student code already exists")
    return crud.create_student(db=db, student=student)

@router.get("/", response_model=List[schemas.Student])
def read_students(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    students = crud.get_students(db, skip=skip, limit=limit)
    return students

@router.get("/{student_id}", response_model=schemas.Student)
def read_student(student_id: int, db: Session = Depends(get_db)):
    db_student = crud.get_student(db, student_id=student_id)
    if db_student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    return db_student

@router.put("/{student_id}", response_model=schemas.Student)
def update_student_data(student_id: int, student_update: schemas.StudentUpdate, db: Session = Depends(get_db)):
    db_student = crud.get_student(db, student_id=student_id)
    if db_student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    
    if student_update.email and student_update.email != db_student.email:
        existing_student = crud.get_student_by_email(db, email=student_update.email)
        if existing_student and existing_student.id != student_id:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered by another student")
            
    return crud.update_student(db=db, student_id=student_id, student_update=student_update)

@router.get("/{student_id}/workshops", response_model=List[schemas.Workshop])
def read_student_workshops(student_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    db_student = crud.get_student(db, student_id=student_id)
    if db_student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    
    workshops = crud.get_workshops_by_student_id(db, student_id=student_id, skip=skip, limit=limit)
    return workshops

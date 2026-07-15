from sqlalchemy.orm import Session
from sqlalchemy import exc
from datetime import datetime

import models, schemas

def get_student(db: Session, student_id: int):
    return db.query(models.Student).filter(models.Student.id == student_id).first()

def get_student_by_email(db: Session, email: str):
    return db.query(models.Student).filter(models.Student.email == email).first()

def get_student_by_code(db: Session, student_code: str):
    return db.query(models.Student).filter(models.Student.student_code == student_code).first()

def get_students(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Student).offset(skip).limit(limit).all()

def create_student(db: Session, student: schemas.StudentCreate):
    db_student = models.Student(**student.model_dump())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student

def update_student(db: Session, student_id: int, student_update: schemas.StudentUpdate):
    db_student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not db_student:
        return None
    
    update_data = student_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_student, key, value)
    
    db.commit()
    db.refresh(db_student)
    return db_student

def get_workshop(db: Session, workshop_id: int):
    return db.query(models.Workshop).filter(models.Workshop.id == workshop_id).first()

def get_workshops(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Workshop).offset(skip).limit(limit).all()

def create_workshop(db: Session, workshop: schemas.WorkshopCreate):
    db_workshop = models.Workshop(**workshop.model_dump())
    db.add(db_workshop)
    db.commit()
    db.refresh(db_workshop)
    return db_workshop

def update_workshop(db: Session, workshop_id: int, workshop_update: schemas.WorkshopUpdate):
    db_workshop = db.query(models.Workshop).filter(models.Workshop.id == workshop_id).first()
    if not db_workshop:
        return None
    
    update_data = workshop_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_workshop, key, value)
    
    db.commit()
    db.refresh(db_workshop)
    return db_workshop

def get_registration(db: Session, registration_id: int):
    return db.query(models.Registration).filter(models.Registration.id == registration_id).first()

def get_registration_by_student_and_workshop(db: Session, student_id: int, workshop_id: int):
    return db.query(models.Registration).filter(
        models.Registration.student_id == student_id,
        models.Registration.workshop_id == workshop_id
    ).first()

def create_registration(db: Session, registration: schemas.RegistrationCreate, student: models.Student, workshop: models.Workshop):
    db_registration = models.Registration(
        student_id=registration.student_id,
        workshop_id=registration.workshop_id
    )
    db.add(db_registration)
    workshop.current_participants += 1
    db.commit()
    db.refresh(db_registration)
    db.refresh(workshop)
    return db_registration

def cancel_registration(db: Session, registration: models.Registration):
    if registration.status == models.RegistrationStatus.REGISTERED:
        registration.status = models.RegistrationStatus.CANCELLED
        if registration.workshop.current_participants > 0:
            registration.workshop.current_participants -= 1
        db.commit()
        db.refresh(registration)
        db.refresh(registration.workshop)
    return registration

def get_workshops_by_student_id(db: Session, student_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Workshop)
             .join(models.Registration)
             .filter(
                 models.Registration.student_id == student_id,
                 models.Registration.status == models.RegistrationStatus.REGISTERED
             )
             .offset(skip).limit(limit).all()

def get_students_by_workshop_id(db: Session, workshop_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Student)
             .join(models.Registration)
             .filter(
                 models.Registration.workshop_id == workshop_id,
                 models.Registration.status == models.RegistrationStatus.REGISTERED
             )
             .offset(skip).limit(limit).all()

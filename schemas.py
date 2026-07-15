from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List

from models import StudentStatus, WorkshopStatus, RegistrationStatus

# Student Schemas
class StudentBase(BaseModel):
    student_code: str = Field(..., max_length=50)
    full_name: str = Field(..., max_length=100)
    email: EmailStr = Field(..., max_length=100)

class StudentCreate(StudentBase):
    pass

class StudentUpdate(BaseModel):
    full_name: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = Field(None, max_length=100)
    status: Optional[StudentStatus] = None

class Student(StudentBase):
    id: int
    status: StudentStatus
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

# Workshop Schemas
class WorkshopBase(BaseModel):
    title: str = Field(..., max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    maximum_participants: int = Field(..., gt=0)
    start_time: datetime

class WorkshopCreate(WorkshopBase):
    pass

class WorkshopUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    maximum_participants: Optional[int] = Field(None, gt=0)
    status: Optional[WorkshopStatus] = None
    start_time: Optional[datetime] = None

class Workshop(WorkshopBase):
    id: int
    current_participants: int
    status: WorkshopStatus
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

# Registration Schemas
class RegistrationCreate(BaseModel):
    student_id: int
    workshop_id: int

class RegistrationUpdate(BaseModel):
    status: RegistrationStatus

class Registration(BaseModel):
    id: int
    student_id: int
    workshop_id: int
    status: RegistrationStatus
    registered_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

# Nested Schemas for relationships
class StudentWithWorkshops(Student):
    workshops: List[Workshop] = []

class WorkshopWithStudents(Workshop):
    students: List[Student] = []

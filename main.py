from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import Base, engine, get_db
import models

from routers import students, workshops, registrations

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Workshop Registration API", version="1.0.0")

@app.on_event("startup")
async def startup_event():
    print("Starting up...")
    # Any startup logic if needed

@app.on_event("shutdown")
async def shutdown_event():
    print("Shutting down...")
    # Any shutdown logic if needed

app.include_router(students.router)
app.include_router(workshops.router)
app.include_router(registrations.router)

@app.get("/", tags=["Root"])
async def root():
    return {"message": "Welcome to the Workshop Registration API! Check /docs for API documentation."}

from app.database import get_db_connection
from app.services.entry import get_entries, save_entry, update_entry, get_summary, get_entry
from fastapi import FastAPI, Depends
from app.auth import verify_access_key
from fastapi.middleware.cors import CORSMiddleware
from app.models import create_tables
from app.schemas import EntryCreate, EntryUpdate, AgentRequest
from app.config import OPENAI_API_KEY
from app.ai import process_message
from fastapi import HTTPException

from app.rate_limit import (
    enforce_general_limit,
    ai_minute_limiter,
    ai_daily_limiter,
    ai_execution_lock
)

create_tables()

app = FastAPI(
    dependencies=[
        Depends(verify_access_key),
        Depends(enforce_general_limit)
    ]
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Endpoint to create a new entry and save it to the database
#  if entry does not already exist
@app.post("/entries")
def create_entry_endpoint(entry: EntryCreate):
    return save_entry(
        entry.date,
        entry.hours_worked,
        entry.hourly_rate
    )


# retrieve all entries from the database and return them as a list
@app.get("/entries")
def get_entries_endpoint():
    return get_entries()

# retrieve a specific entry by its date and return it
@app.get("/entries/{date}")
def get_entry_endpoint(date: str):
    return get_entry(date)
    
# get summary of of all entries from a specified date range
@app.get("/summary")
def get_summary_endpoint(start_date: str, end_date: str):
    return get_summary(start_date, end_date)

# update an existing entry by its date with new data
@app.put("/entries/{date}")
def update_entry_endpoint(date: str, entry: EntryUpdate):
    return update_entry(
        date,
        entry.hours_worked,
        entry.hourly_rate
    )

# creating an agent endpoint
@app.post("/agent")
def agent_endpoint(request: AgentRequest):

    if not ai_execution_lock.acquire(blocking=False):
        raise HTTPException(
            status_code=429,
            detail="Another AI request is already processing.",
            headers={"Retry-After": "5"}
        )

    try:
        ai_minute_limiter.check()
        ai_daily_limiter.check()

        response = process_message(request.message)

        return {"response": response}

    finally:
        ai_execution_lock.release()

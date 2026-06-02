import sqlite3
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

# Allow your frontend file to talk to the backend API safely
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Connect to SQLite (it will automatically create 'database.db' file)
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    # Let's create a simple test table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS allocations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            consultant_name TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

init_db()

# Define what data our API expects to receive
class Allocation(BaseModel):
    consultant_name: str
    role: str

@app.get("/api/allocations")
def get_allocations():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    # Fetch all allocations, sorting so that 'Lead' roles come first
    cursor.execute("""
        SELECT consultant_name, role 
        FROM allocations 
        ORDER BY CASE WHEN role = 'Lead' THEN 0 ELSE 1 END, id
    """)
    allocations = cursor.fetchall()
    conn.close()
    return {"allocations": [{"consultant_name": row[0], "role": row[1]} for row in allocations]}

@app.post("/api/allocations")
def add_allocation(allocation: Allocation):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO allocations (consultant_name, role) 
        VALUES (?, ?)
    """, (allocation.consultant_name, allocation.role))
    conn.commit()
    conn.close()
    return {"message": "Allocation added successfully!"}
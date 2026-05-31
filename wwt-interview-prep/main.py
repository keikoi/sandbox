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
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

# Define what data our API expects to receive
class Item(BaseModel):
    name: str

@app.get("/api/items")
def get_items():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items")
    rows = cursor.fetchall()
    conn.close()
    # Format the data cleanly into a list of dictionaries
    return [{"id": r[0], "name": r[1]} for r in rows]

@app.post("/api/items")
def create_item(item: Item):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO items (name) VALUES (?)", (item.name,))
    conn.commit()
    conn.close()
    return {"message": "Success!", "added": item.name}

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
from datetime import datetime
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = 'chatlogs.db'

def init_db():
    if not os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            CREATE TABLE chat (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_input TEXT,
                bot_response TEXT,
                timestamp TEXT
            )
        ''')
        conn.commit()
        conn.close()

init_db()

def generate_response(user_text: str) -> str:
    return f"Echo from bot: {user_text[::-1]}"

@app.get("/")
async def root():
    return {"message": "ChatGPT Clone backend is running!"}

@app.post("/chat")
async def chat(request: Request):
    data = await request.json()
    user_input = data.get("user_input", "")
    bot_response = generate_response(user_input)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO chat (user_input, bot_response, timestamp) VALUES (?, ?, ?)", 
              (user_input, bot_response, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()

    return JSONResponse(content={"bot_response": bot_response})

from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from pydantic import BaseModel
import os
from datetime import datetime
import uuid

app = FastAPI(title="MaxTech Enterprise Portal", version="1.0.0")

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Templates
templates = Jinja2Templates(directory="app/static")

# Mock data (replace with real DB)
GROUPS = ["admins", "editors", "executives", "finance", "hr", "it", "logistics", "marketing", "procurements"]
USERS = {
    "admin": {"role": "admins", "name": "System Admin"},
    "john": {"role": "executives", "name": "John Doe"},
    "jane": {"role": "finance", "name": "Jane Smith"}
}
FEEDS = []

class FeedItem(BaseModel):
    id: str
    content: str
    author: str
    group: str
    timestamp: str

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "feeds": FEEDS})

@app.post("/api/feeds")
async def post_feed(item: FeedItem):
    new_feed = {
        "id": str(uuid.uuid4()),
        "content": item.content,
        "author": item.author,
        "group": item.group,
        "timestamp": datetime.now().isoformat()
    }
    FEEDS.append(new_feed)
    return {"status": "posted", "feed": new_feed}

@app.get("/api/feeds")
async def get_feeds():
    return FEEDS[-10:]  # Last 10 feeds

@app.get("/api/groups")
async def get_groups():
    return GROUPS

@app.get("/files")
async def nextcloud_proxy():
    return HTMLResponse("""
    <div style="padding: 40px; text-align: center;">
        <h1>📁 Nextcloud Files</h1>
        <p><a href="http://nextcloud.maxtech.local" target="_blank">Open Nextcloud</a></p>
        <p>Integrated file sharing for all teams</p>
    </div>
    """)

@app.get("/mail")
async def mailcow_proxy():
    return HTMLResponse("""
    <div style="padding: 40px; text-align: center;">
        <h1>✉️ Mailcow Email</h1>
        <p><a href="http://mail.maxtech.local" target="_blank">Open Mailcow</a></p>
        <p>Enterprise email for MaxTech teams</p>
    </div>
    """)

@app.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/api/login")
async def login(username: str, password: str):
    if username in USERS and password == "maxtech123":
        return {"user": USERS[username], "token": "mock-jwt-token"}
    raise HTTPException(status_code=401, detail="Invalid credentials")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

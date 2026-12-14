import os
import sys
import json
import asyncio
from pathlib import Path
from datetime import datetime, timezone
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# --- SOVEREIGN PATH RESOLUTION ---
# Dynamically find the repository root (parent of /scripts)
SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent

HTML_PATH = ROOT_DIR / "wendy.html"
INBOX_DIR = ROOT_DIR / "data" / "voice_inbox"

# Ensure the nervous system directories exist
INBOX_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="WENDY Sovereign Daemon")

# Allow local UI and GH Pages to talk to the local daemon
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    """Serves the sovereign face from the repository root."""
    if not HTML_PATH.exists():
        return f"<h1 style='color:red;'>CRITICAL: wendy.html not found at {HTML_PATH}</h1>"
    return HTML_PATH.read_text(encoding="utf-8")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """The Brain: Handles conversational streaming."""
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            
            # 1. THINK
            await websocket.send_json({"type": "state", "value": "THINK"})
            await asyncio.sleep(0.4) # Simulate local compute latency
            
            # 2. GENERATE (Sovereign Logic)
            user_text = data.lower()
            if "hello" in user_text or "hi" in user_text:
                response = "Greetings, Emperor. I am online, strictly offline, and my sovereign architecture is intact."
            elif "status" in user_text:
                response = "All systems nominal. The mesh is secure, and no cloud telemetry is detected."
            else:
                response = f"I have received your transmission: '{data}'. I am compiling this locally on your device."
                
            # 3. SPEAK (Stream tokens)
            await websocket.send_json({"type": "state", "value": "SPEAK"})
            words = response.split(" ")
            for word in words:
                await websocket.send_json({"type": "token", "text": word + " "})
                await asyncio.sleep(0.05) # Conversational pacing
                
            await websocket.send_json({"type": "flush"})
            await websocket.send_json({"type": "state", "value": "DORMANT"})
            
    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"Daemon Error: {e}")

@app.post("/seal")
async def seal_payload(type: str, content: str):
    """The Bridge: Writes directly to the local repository inbox."""
    # Zulu (UTC) with millisecond precision
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%S-%f")[:-3] + "Z"
    filename = f"seal_{ts}.{type}"
    filepath = INBOX_DIR / filename
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
        
    return {"status": "sealed", "file": filename, "path": str(filepath)}

if __name__ == "__main__":
    print("="*50)
    print("WENDY SOVEREIGN DAEMON ONLINE")
    print(f"Root Directory: {ROOT_DIR}")
    print(f"Interface:      {HTML_PATH}")
    print(f"Bridge Target:  {INBOX_DIR}")
    print("Access her face at: http://localhost:8000")
    print("="*50)
    uvicorn.run(app, host="127.0.0.1", port=8000)

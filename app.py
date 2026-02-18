from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from datetime import datetime
import uvicorn
import threading
import json
import os
from engine import ANPRPro

app = FastAPI(title="Intelligent Vehicle Surveillance System")

# Configuration
CAMERA_INDEX = int(os.getenv('CAMERA_INDEX', '0'))  # Allow setting camera index via environment variable

# Data files
DATA_DIR = 'data'
VEHICLES_FILE = os.path.join(DATA_DIR, 'vehicles.json')
LOGS_FILE = os.path.join(DATA_DIR, 'logs.json')

# ANPR Engine
anpr_engine = ANPRPro()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

def load_vehicles():
    if os.path.exists(VEHICLES_FILE):
        with open(VEHICLES_FILE, 'r') as f:
            return json.load(f)
    return []

def load_logs():
    if os.path.exists(LOGS_FILE):
        with open(LOGS_FILE, 'r') as f:
            return json.load(f)
    return []

def save_vehicles(vehicles):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(VEHICLES_FILE, 'w') as f:
        json.dump(vehicles, f, indent=2)

class VehicleRegister(BaseModel):
    plate: str
    owner: str
    model: str
    access_type: str

@app.get("/get_logs", response_class=JSONResponse)
async def get_logs(limit: int = 50):
    logs = load_logs()
    # Sort by timestamp descending and limit
    sorted_logs = sorted(logs, key=lambda x: x.get('timestamp', ''), reverse=True)
    return sorted_logs[:limit]

@app.post("/register")
async def register_vehicle(vehicle: VehicleRegister):
    vehicles = load_vehicles()
    existing = next((v for v in vehicles if v['plate'] == vehicle.plate), None)
    if existing:
        raise HTTPException(status_code=400, detail="Vehicle already registered")
    
    vehicle_data = vehicle.dict()
    vehicle_data['blacklisted'] = vehicle.access_type.lower() == 'blacklisted'
    vehicles.append(vehicle_data)
    save_vehicles(vehicles)
    return {"message": "Vehicle registered successfully"}

@app.get("/analytics", response_class=JSONResponse)
async def get_analytics():
    analytics = anpr_engine.get_analytics()
    return analytics

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    return HTMLResponse(content=open("dashboard.html").read(), status_code=200)

@app.get("/", response_class=HTMLResponse)
async def root():
    return await dashboard()

# Start camera feed in background thread
def start_camera():
    try:
        print(f"Initializing camera feed with index {CAMERA_INDEX}...")
        anpr_engine.run_camera_feed(CAMERA_INDEX)
    except Exception as e:
        print(f"Camera initialization failed: {e}")
        print("System will continue without camera. You can still use the dashboard.")

camera_thread = threading.Thread(target=start_camera, daemon=True)
camera_thread.start()

if __name__ == "__main__":
    print("Starting Intelligent Vehicle Surveillance System...")
    print("Dashboard available at: http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
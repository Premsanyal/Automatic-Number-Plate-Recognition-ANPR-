import json
import os
from datetime import datetime, timedelta

# Create data directory if it doesn't exist
os.makedirs('data', exist_ok=True)

# Test camera availability
try:
    import cv2
    print("Testing camera availability...")
    available_cameras = []
    for i in range(5):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            available_cameras.append(i)
            cap.release()
    
    if available_cameras:
        print(f"✅ Found cameras at indices: {available_cameras}")
    else:
        print("⚠️  No cameras detected. System will run without camera functionality.")
        print("   You can still test the dashboard and register vehicles manually.")
        
except ImportError:
    print("OpenCV not available for camera testing")

# Dummy registered vehicles
dummy_vehicles = [
    {
        'plate': 'ABC123',
        'owner': 'John Doe',
        'model': 'Toyota Camry',
        'access_type': 'Allowed',
        'blacklisted': False
    },
    {
        'plate': 'XYZ789',
        'owner': 'Jane Smith',
        'model': 'Honda Civic',
        'access_type': 'Allowed',
        'blacklisted': False
    },
    {
        'plate': 'BAD001',
        'owner': 'Suspicious Person',
        'model': 'Unknown',
        'access_type': 'Blacklisted',
        'blacklisted': True
    }
]

# Dummy logs
dummy_logs = [
    {
        'plate': 'ABC123',
        'timestamp': (datetime.now() - timedelta(hours=2)).isoformat(),
        'event': 'Entry',
        'image_url': '/static/captures/ABC123_entry.jpg',
        'plate_crop_url': '/static/captures/ABC123_plate.jpg'
    },
    {
        'plate': 'XYZ789',
        'timestamp': (datetime.now() - timedelta(hours=1)).isoformat(),
        'event': 'Entry',
        'image_url': '/static/captures/XYZ789_entry.jpg',
        'plate_crop_url': '/static/captures/XYZ789_plate.jpg'
    }
]

# Save to JSON files
with open('data/vehicles.json', 'w') as f:
    json.dump(dummy_vehicles, f, indent=2)

with open('data/logs.json', 'w') as f:
    json.dump(dummy_logs, f, indent=2)

print("Database initialized with dummy data in JSON files.")
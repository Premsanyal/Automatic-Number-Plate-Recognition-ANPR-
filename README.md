# Intelligent Vehicle Surveillance System

A professional-grade ANPR (Automatic Number Plate Recognition) system with advanced features for vehicle surveillance.

## Features

- **YOLOv8-based Plate Detection**: Accurate localization of license plates using deep learning.
- **Perspective Correction**: Deskewing of angled plates using 4-point perspective transform.
- **Stateful Entry/Exit**: Cooldown logic to prevent multiple detections of the same vehicle.
- **Security Features**: Blacklist detection with alerts.
- **Image Buffering**: Saves high-quality images of vehicles and plates.
- **Real-time Dashboard**: Modern UI with live updates, charts, and logs.
- **JSON-based Storage**: Persistent storage of logs and vehicle data using JSON files.
- **Headless Operation**: Runs as a web service without requiring GUI display.

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Install Tesseract OCR**:
   - Download from: https://github.com/UB-Mannheim/tesseract/wiki
   - Update the path in `engine.py` if necessary.

3. **Download YOLOv8 Model**:
   - Download a pre-trained license plate detection model (e.g., `license_plate_detector.pt`) from Roboflow or train your own.
   - Place it in the project root directory.

4. **Initialize Data Files**:
   ```bash
   python setup_db.py
   ```
   This creates JSON files for storing vehicle and log data.

5. **Run the Application**:
   ```bash
   python app.py
   ```

6. **Access Dashboard**:
   - Open http://localhost:8000 in your browser.

## Testing Without Camera

If you don't have a camera available, you can still test the system:

```bash
# Run the API test script
python test_api.py
```

This will test all endpoints and verify the system is working correctly.

## API Endpoints

- `GET /get_logs`: Retrieve recent logs.
- `POST /register`: Register a new vehicle.
- `GET /analytics`: Get traffic analytics data.

## Requirements

- Python 3.8+
- Webcam or IP camera
- Tesseract OCR installed
- YOLOv8 license plate detection model

## Camera Setup

The system automatically detects available cameras. If you encounter camera errors:

1. **Check Camera Connection**: Ensure your webcam is properly connected
2. **Close Other Applications**: Make sure no other apps are using the camera
3. **Camera Permissions**: Grant camera access to your Python application
4. **Specify Camera Index**: Set environment variable `CAMERA_INDEX=1` (or other number)
5. **Run as Administrator**: Some systems require elevated privileges for camera access

### Setting Camera Index:
```bash
# Windows
set CAMERA_INDEX=1
python app.py

# Linux/Mac
CAMERA_INDEX=1 python app.py
```

## Notes

- The system runs headlessly as a web service
- Camera feed processing happens in the background
- No GUI windows are displayed during operation
- All results are accessible through the web dashboard
- System continues to work even without a camera (for testing dashboard functionality)

## Notes

- Ensure your camera is connected and accessible.
- The system uses threading for camera processing to avoid UI lag.
- Images are saved in `static/captures/` and served via the dashboard.
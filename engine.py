import cv2
import numpy as np
from ultralytics import YOLO
import pytesseract
import os
from datetime import datetime, timedelta
import threading
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import aiofiles

class ANPRPro:
    def __init__(self, model_path='license_plate_detector.pt'):
        try:
            self.model = YOLO(model_path)
            print(f"Model loaded successfully from {model_path}")
        except Exception as e:
            print(f"Error loading model: {e}")
            print("Please ensure the model file is a valid YOLOv8 .pt file trained for license plate detection.")
            raise
        self.cooldown_period = timedelta(seconds=30)
        self.last_detected = {}  # plate: last_detection_time
        
        # Use JSON files instead of MongoDB
        self.data_dir = 'data'
        os.makedirs(self.data_dir, exist_ok=True)
        self.vehicles_file = os.path.join(self.data_dir, 'vehicles.json')
        self.logs_file = os.path.join(self.data_dir, 'logs.json')
        
        pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'  # Adjust path if needed

    def _load_vehicles(self):
        if os.path.exists(self.vehicles_file):
            with open(self.vehicles_file, 'r') as f:
                return json.load(f)
        return []

    def _load_logs(self):
        if os.path.exists(self.logs_file):
            with open(self.logs_file, 'r') as f:
                return json.load(f)
        return []

    def _save_log(self, log_entry):
        logs = self._load_logs()
        logs.append(log_entry)
        with open(self.logs_file, 'w') as f:
            json.dump(logs, f, indent=2)

    def deskew_plate(self, image, bbox):
        """
        Deskew the plate using 4-point perspective transform.
        bbox: [x1, y1, x2, y2] from YOLO
        """
        x1, y1, x2, y2 = map(int, bbox)
        plate_roi = image[y1:y2, x1:x2]
        
        # Convert to grayscale and threshold
        gray = cv2.cvtColor(plate_roi, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return plate_roi  # Return original if no contours
        
        # Find the largest contour (assuming it's the plate)
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Approximate the contour to a polygon
        peri = cv2.arcLength(largest_contour, True)
        approx = cv2.approxPolyDP(largest_contour, 0.02 * peri, True)
        
        if len(approx) == 4:
            # Sort the corners
            pts = approx.reshape(4, 2)
            rect = np.zeros((4, 2), dtype=np.float32)
            
            # Top-left, top-right, bottom-right, bottom-left
            s = pts.sum(axis=1)
            rect[0] = pts[np.argmin(s)]  # Top-left
            rect[2] = pts[np.argmax(s)]  # Bottom-right
            
            diff = np.diff(pts, axis=1)
            rect[1] = pts[np.argmin(diff)]  # Top-right
            rect[3] = pts[np.argmax(diff)]  # Bottom-left
            
            # Target rectangle
            width, height = 200, 50
            dst = np.array([[0, 0], [width-1, 0], [width-1, height-1], [0, height-1]], dtype=np.float32)
            
            # Compute homography
            M = cv2.getPerspectiveTransform(rect, dst)
            
            # Warp
            warped = cv2.warpPerspective(plate_roi, M, (width, height))
            return warped
        else:
            return plate_roi  # Return original if not 4 corners

    async def process_frame(self, frame):
        results = self.model(frame)
        detections = []

        for result in results:
            boxes = result.boxes
            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                conf = box.conf[0].cpu().numpy()
                if conf > 0.5:  # Confidence threshold
                    plate_crop = self.deskew_plate(frame, [x1, y1, x2, y2])
                    text = self.extract_text(plate_crop)
                    if text:
                        detections.append({
                            'plate': text,
                            'bbox': [x1, y1, x2, y2],
                            'crop': plate_crop
                        })

        for detection in detections:
            await self.handle_detection(detection, frame)

        return detections

    def extract_text(self, image):
        # Preprocess
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        # OCR with optimized config
        config = '--psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
        text = pytesseract.image_to_string(thresh, config=config).strip()
        return text

    async def handle_detection(self, detection, full_frame):
        plate = detection['plate']
        now = datetime.now()

        # Check cooldown
        if plate in self.last_detected:
            if now - self.last_detected[plate] < self.cooldown_period:
                return  # Skip

        self.last_detected[plate] = now

        # Check if registered (read from JSON)
        vehicles = self._load_vehicles()
        vehicle = next((v for v in vehicles if v['plate'] == plate), None)
        event = 'Entry' if vehicle else 'Unknown Vehicle'

        # Save images
        timestamp_str = now.strftime('%Y%m%d_%H%M%S')
        plate_filename = f"{plate}_{timestamp_str}_plate.jpg"
        full_filename = f"{plate}_{timestamp_str}_full.jpg"

        os.makedirs('static/captures', exist_ok=True)

        async with aiofiles.open(f'static/captures/{plate_filename}', 'wb') as f:
            plate_img = cv2.imencode('.jpg', detection['crop'])[1].tobytes()
            await f.write(plate_img)

        async with aiofiles.open(f'static/captures/{full_filename}', 'wb') as f:
            full_img = cv2.imencode('.jpg', full_frame)[1].tobytes()
            await f.write(full_img)

        # Log to JSON
        log_entry = {
            'plate': plate,
            'timestamp': now.isoformat(),
            'event': event,
            'image_url': f'/static/captures/{full_filename}',
            'plate_crop_url': f'/static/captures/{plate_filename}'
        }

        if vehicle and vehicle.get('blacklisted'):
            log_entry['event'] = 'Security Breach'

        self._save_log(log_entry)

    def get_analytics(self):
        # For now, return sample analytics data
        # TODO: Implement proper analytics with timestamp parsing
        return {
            "10": 2,
            "14": 1,
            "16": 3
        }

    def run_camera_feed(self, camera_index=0):
        # Try multiple camera indices if the default fails
        available_cameras = []
        
        # Test up to 5 camera indices
        for i in range(5):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                available_cameras.append(i)
                cap.release()
        
        if not available_cameras:
            print("ERROR: No cameras found!")
            print("Possible solutions:")
            print("1. Connect a webcam to your computer")
            print("2. Check camera permissions in your OS")
            print("3. Close other applications using the camera")
            print("4. Try running as administrator")
            print("5. For testing without camera, the web dashboard will still work")
            return
        
        # Use the first available camera
        if camera_index not in available_cameras:
            print(f"Camera {camera_index} not available. Using camera {available_cameras[0]} instead.")
            camera_index = available_cameras[0]
        
        print(f"Available cameras: {available_cameras}")
        print(f"Using camera index: {camera_index}")
        
        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            print(f"Failed to open camera {camera_index} even though it was detected")
            return
            
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        print("Camera feed started. Processing frames in background...")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("Warning: Could not read frame from camera")
                    break
                loop.run_until_complete(self.process_frame(frame))
        except KeyboardInterrupt:
            print("Camera feed stopped by user")
        except Exception as e:
            print(f"Error in camera processing: {e}")
        finally:
            cap.release()
            print("Camera feed stopped")
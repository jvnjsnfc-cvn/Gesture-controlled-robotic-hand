import math
import time

import cv2
import mediapipe as mp
import serial
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# --- 1. CONFIGURATION ---
MODEL_PATH = 'hand_landmarker.task'
DROIDCAM_URL = "http://192.168.1.5:4747/video"
SERIAL_PORT = 'COM3'  # Ensure this matches your Arduino port
BAUD_RATE = 9600

# Landmark Indices for Fingers
TIPS = [4, 8, 12, 16, 20]
KNUCKLES = [2, 6, 10, 14, 18]

# Define the Wireframe Connections (Skeleton)
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),      # Thumb
    (0, 5), (5, 6), (6, 7), (7, 8),      # Index
    (9, 10), (10, 11), (11, 12),         # Middle
    (13, 14), (14, 15), (15, 16),        # Ring
    (0, 17), (17, 18), (18, 19), (19, 20),# Pinky
    (5, 9), (9, 13), (13, 17)            # Palm
]

# --- 2. INITIALIZATION ---
# Connect to Arduino
try:
    arduino = serial.Serial(port=SERIAL_PORT, baudrate=BAUD_RATE, timeout=0.1)
    time.sleep(2)
    print("✓ Connected to Arduino")
except:
    arduino = None
    print("✗ Arduino NOT found. Running in Simulation Mode.")

# Setup MediaPipe
base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO,
    num_hands=1
)

# Setup Camera
cap = cv2.VideoCapture(DROIDCAM_URL)
if not cap.isOpened():
    print("ERROR: Could not connect to DroidCam.")
    exit()

# Setup Video Recorder
frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fourcc = cv2.VideoWriter_fourcc(*'XVID')
# Video will be saved as 'hand_tracking_video.avi'
out = cv2.VideoWriter('hand_tracking_video.avi', fourcc, 20.0, (frame_width, frame_height))

# --- 3. MAIN LOOP ---
with vision.HandLandmarker.create_from_options(options) as detector:
    last_send_time = 0
    print("▶ System Running. Press 'q' to stop and save.")

    while cap.isOpened():
        success, frame = cap.read()
        if not success: break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        timestamp_ms = int(time.time() * 1000)
        detection_result = detector.detect_for_video(mp_image, timestamp_ms)

        if detection_result.hand_landmarks:
            for landmarks in detection_result.hand_landmarks:
                finger_states = [0, 0, 0, 0, 0]

                # --- 1. FINGER LOGIC ---
                # Thumb (Distance between tip 4 and pinky base 17)
                dist = math.sqrt((landmarks[4].x - landmarks[17].x) ** 2 +
                                 (landmarks[4].y - landmarks[17].y) ** 2)
                if dist > 0.18: finger_states[0] = 1

                # Other 4 Fingers (Vertical)
                for i in range(1, 5):
                    if landmarks[TIPS[i]].y < landmarks[KNUCKLES[i]].y:
                        finger_states[i] = 1

                # --- 2. SEND TO ARDUINO ---
                if arduino and (time.time() - last_send_time > 0.05):
                    data_string = "$" + "".join(map(str, finger_states))
                    arduino.write(data_string.encode())
                    last_send_time = time.time()

                # --- 3. DRAW WIREFRAME (SKELETON) ---
                # Convert normalized landmarks to pixel points
                points = []
                for lm in landmarks:
                    points.append((int(lm.x * w), int(lm.y * h)))

                # Draw Connections (Lines)
                for connection in HAND_CONNECTIONS:
                    start_idx = connection[0]
                    end_idx = connection[1]
                    cv2.line(frame, points[start_idx], points[end_idx], (255, 255, 255), 2)

                # Draw Joints (Dots)
                for pt in points:
                    cv2.circle(frame, pt, 5, (0, 255, 0), -1)

                # Visual Feedback Text
                cv2.putText(frame, f"Sending: {finger_states}", (20, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        # --- 4. RECORDER UI & WRITING ---
        # Draw a blinking "REC" red dot
        if int(time.time()) % 2 == 0:
            cv2.circle(frame, (w - 100, 30), 8, (0, 0, 255), -1)
        cv2.putText(frame, "REC", (w - 85, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        # Write the frame to the video file
        out.write(frame)

        # Show Output
        cv2.imshow('MediaPipe to Arduino', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

# --- 4. CLEANUP ---
if arduino: arduino.close()
cap.release()
out.release() # CRITICAL: This saves the video file correctly
cv2.destroyAllWindows()
print("✔ Done! Video saved as 'hand_tracking_video.avi'")

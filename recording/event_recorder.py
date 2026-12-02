import cv2
import os
import time
from datetime import datetime
from collections import deque

# Create event storage directory
EVENT_FOLDER = "videos/events"
os.makedirs(EVENT_FOLDER, exist_ok=True)

# Camera configuration
CAMERA_SOURCE = 0

# Recording configuration
PRE_EVENT_SECONDS = 5
POST_EVENT_SECONDS = 5
MIN_MOTION_AREA = 1000

# Connect camera
camera = cv2.VideoCapture(CAMERA_SOURCE)

if not camera.isOpened():
    print("[ERROR] Unable to open camera")
    exit()

# Get camera properties
fps = camera.get(cv2.CAP_PROP_FPS)

if fps <= 0 or fps > 60:
    fps = 20

width = int(camera.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(camera.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Background subtractor
background = cv2.createBackgroundSubtractorMOG2(
    history=500,
    varThreshold=40,
    detectShadows=True
)

# Pre-event frame buffer
pre_event_buffer = deque(maxlen=int(fps * PRE_EVENT_SECONDS))

# Recording variables
recording = False
writer = None
last_motion_time = 0
event_number = 0

print("[INFO] CloudVision Intelligent Recording Started")
print("[INFO] Press Q to stop")

while True:

    success, frame = camera.read()

    if not success:
        print("[ERROR] Camera frame unavailable")
        break

    # Detect motion
    mask = background.apply(frame)

    _, mask = cv2.threshold(
        mask, 200, 255, cv2.THRESH_BINARY
    )

    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    motion_detected = False

    for contour in contours:

        if cv2.contourArea(contour) > MIN_MOTION_AREA:
            motion_detected = True
            break

    current_time = time.time()

    # Save previous frames in memory
    pre_event_buffer.append(frame.copy())

    # Start recording when motion is detected
    if motion_detected:

        last_motion_time = current_time

        if not recording:

            event_number += 1

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            filename = f"EVENT_{event_number}_{timestamp}.mp4"

            filepath = os.path.join(EVENT_FOLDER, filename)

            fourcc = cv2.VideoWriter_fourcc(*"mp4v")

            writer = cv2.VideoWriter(
                filepath,
                fourcc,
                fps,
                (width, height)
            )

            if not writer.isOpened():
                print("[ERROR] Unable to create video file")
                writer = None
                break

            # Write pre-event frames
            for buffered_frame in pre_event_buffer:
                writer.write(buffered_frame)

            recording = True

            print(f"[EVENT] Recording started: {filename}")

    # Continue recording
    if recording and writer is not None:

        writer.write(frame)

        # Stop after motion ends for POST_EVENT_SECONDS
        if current_time - last_motion_time >= POST_EVENT_SECONDS:

            writer.release()
            writer = None

            recording = False

            print("[EVENT] Recording saved successfully")

    # Display status
    if recording:
        status = "RECORDING EVENT"
        color = (0, 0, 255)
    elif motion_detected:
        status = "MOTION DETECTED"
        color = (0, 255, 255)
    else:
        status = "MONITORING"
        color = (0, 255, 0)

    cv2.putText(
        frame,
        status,
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        color,
        2
    )

    cv2.imshow("CloudVision Intelligent Recording", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release resources
if writer is not None:
    writer.release()

camera.release()
cv2.destroyAllWindows()

print("[INFO] CloudVision Recording Stopped")
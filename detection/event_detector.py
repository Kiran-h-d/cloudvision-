import cv2
import os
import argparse
import subprocess
import uuid

from ultralytics import YOLO
from collections import deque
from datetime import datetime


# ==========================================
# CONFIGURATION
# ==========================================

MODEL_NAME = "yolo26n.pt"

TARGET_OBJECTS = [
    "person",
    "car",
    "motorcycle",
    "bus",
    "truck",
    "bicycle"
]

PRE_EVENT_SECONDS = 3
POST_EVENT_SECONDS = 5

CONFIDENCE = 0.45
DETECTION_INTERVAL = 5

OUTPUT_FOLDER = "videos/events"


# ==========================================
# CONVERT AVI TO FINALIZED MP4
# ==========================================

def convert_to_mp4(input_file, output_file):

    if not os.path.exists(input_file):
        print("[ERROR] Temporary video not found.")
        return False

    command = [
        "ffmpeg",
        "-i", input_file,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-an",
        "-y",
        output_file
    ]

    try:

        result = subprocess.run(
            command,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            print("[ERROR] FFmpeg conversion failed.")
            print(result.stderr[-2000:])
            return False

        if not os.path.exists(output_file):
            return False

        if os.path.getsize(output_file) == 0:
            return False

        # Verify the generated MP4
        check = subprocess.run(
            [
                "ffprobe",
                "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                output_file
            ],
            capture_output=True,
            text=True
        )

        if check.returncode != 0 or not check.stdout.strip():
            print("[ERROR] Generated MP4 validation failed.")
            return False

        print("[SUCCESS] MP4 created and verified:", output_file)

        os.remove(input_file)

        return True

    except Exception as error:

        print("[ERROR] Conversion error:", error)

        return False


# ==========================================
# AI EVENT DETECTION
# ==========================================

def detect_events(video_path):

    if not os.path.exists(video_path):
        print("[ERROR] Video file not found:", video_path)
        return

    print("[INFO] Loading YOLO model...")

    model = YOLO(MODEL_NAME)

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print("[ERROR] Cannot open video:", video_path)
        return

    fps = cap.get(cv2.CAP_PROP_FPS)

    if not fps or fps <= 0:
        fps = 25

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if width <= 0 or height <= 0:
        print("[ERROR] Invalid video dimensions.")
        cap.release()
        return

    pre_buffer = deque(
        maxlen=max(1, int(fps * PRE_EVENT_SECONDS))
    )

    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    recording = False
    inactive_frames = 0

    event_writer = None
    temp_path = None
    output_path = None

    event_count = 0
    frame_count = 0

    post_event_frames = int(fps * POST_EVENT_SECONDS)

    video_name = os.path.splitext(
        os.path.basename(video_path)
    )[0]

    print("[INFO] Processing:", video_path)
    print("[INFO] Starting AI event detection...")

    def finish_event():

        nonlocal event_writer
        nonlocal temp_path
        nonlocal output_path
        nonlocal recording

        if event_writer is not None:

            event_writer.release()
            event_writer = None

            print("[INFO] Finalizing event video...")

            success = convert_to_mp4(
                temp_path,
                output_path
            )

            if not success:
                print("[ERROR] Event video could not be finalized.")

            recording = False

            temp_path = None
            output_path = None

    try:

        while True:

            ret, frame = cap.read()

            if not ret:
                break

            frame_count += 1

            detected = False

            # Run YOLO periodically

            if frame_count % DETECTION_INTERVAL == 0:

                results = model(
                    frame,
                    conf=CONFIDENCE,
                    verbose=False
                )

                for result in results:

                    for box in result.boxes:

                        class_id = int(box.cls[0])

                        class_name = model.names[class_id]

                        if class_name in TARGET_OBJECTS:

                            detected = True

                            print(
                                f"[DETECTED] {class_name} | "
                                f"Confidence: {float(box.conf[0]):.2f}"
                            )

            # ==================================
            # START EVENT
            # ==================================

            if detected:

                inactive_frames = 0

                if not recording:

                    event_count += 1

                    timestamp = datetime.now().strftime(
                        "%Y%m%d_%H%M%S_%f"
                    )

                    unique_id = uuid.uuid4().hex[:6]

                    filename = (
                        f"{video_name}_EVENT_{event_count}_"
                        f"{timestamp}_{unique_id}"
                    )

                    temp_path = os.path.join(
                        OUTPUT_FOLDER,
                        filename + ".avi"
                    )

                    output_path = os.path.join(
                        OUTPUT_FOLDER,
                        filename + ".mp4"
                    )

                    fourcc = cv2.VideoWriter_fourcc(*"MJPG")

                    event_writer = cv2.VideoWriter(
                        temp_path,
                        fourcc,
                        fps,
                        (width, height)
                    )

                    if not event_writer.isOpened():

                        print("[ERROR] Cannot create temporary video.")

                        event_writer.release()
                        event_writer = None

                        break

                    # Write pre-event frames

                    for buffered_frame in pre_buffer:

                        event_writer.write(buffered_frame)

                    recording = True

                    print("[EVENT] Recording started:", filename)

            elif recording:

                inactive_frames += 1

            # ==================================
            # WRITE EVENT FRAMES
            # ==================================

            if recording and event_writer is not None:

                event_writer.write(frame)

                if inactive_frames >= post_event_frames:

                    print("[EVENT] Recording completed.")

                    finish_event()

            # Store recent frames

            pre_buffer.append(frame.copy())

    except Exception as error:

        print("[ERROR] Detection failed:", error)

    finally:

        # Finalize unfinished event

        if event_writer is not None:

            print("[INFO] Finalizing last event...")

            finish_event()

        cap.release()

    print("\n========== AI EVENT DETECTION REPORT ==========")

    print("Input video:", video_path)

    print("Total frames processed:", frame_count)

    print("Events created:", event_count)

    print("Output folder:", OUTPUT_FOLDER)

    print("[SUCCESS] Event detection completed.")


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="CloudVision AI CCTV Event Detector"
    )

    parser.add_argument(
        "video",
        help="Path to CCTV video"
    )

    args = parser.parse_args()

    detect_events(args.video)
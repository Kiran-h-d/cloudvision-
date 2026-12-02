import cv2
import os
import time
from datetime import datetime

CAMERA_INDEX = 0
OUTPUT_FOLDER = "videos/original"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)


def start_monitoring():

    camera = cv2.VideoCapture(CAMERA_INDEX)

    if not camera.isOpened():
        print("[ERROR] Cannot access webcam.")
        return

    print("[SUCCESS] CCTV camera connected.")
    print("[INFO] Press Q to stop monitoring.")

    fps = camera.get(cv2.CAP_PROP_FPS)

    if not fps or fps <= 0:
        fps = 20

    width = int(camera.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(camera.get(cv2.CAP_PROP_FRAME_HEIGHT))

    recording = False
    writer = None
    start_time = 0

    while True:

        ret, frame = camera.read()

        if not ret:
            print("[ERROR] Cannot read camera.")
            break

        cv2.putText(
            frame,
            "CLOUDVISION LIVE MONITORING",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.imshow("CloudVision CCTV Monitor", frame)

        # Start a new recording every 30 seconds
        if not recording:

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            filename = os.path.join(
                OUTPUT_FOLDER,
                f"CCTV_{timestamp}.mp4"
            )

            fourcc = cv2.VideoWriter_fourcc(*"mp4v")

            writer = cv2.VideoWriter(
                filename,
                fourcc,
                fps,
                (width, height)
            )

            recording = True
            start_time = time.time()

            print("[RECORDING] Started:", filename)

        writer.write(frame)

        if time.time() - start_time >= 30:

            writer.release()
            writer = None
            recording = False

            print("[RECORDING] Completed.")

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    if writer is not None:
        writer.release()

    camera.release()
    cv2.destroyAllWindows()

    print("[INFO] CCTV monitoring stopped.")


if __name__ == "__main__":
    start_monitoring()
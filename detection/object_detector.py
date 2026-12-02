import cv2
import sys
from ultralytics import YOLO

# Load lightweight pretrained YOLO model
print("[INFO] Loading YOLO model...")

model = YOLO("yolo26n.pt")

print("[SUCCESS] YOLO model loaded!")

# Objects important for CCTV monitoring
TARGET_OBJECTS = {
    "person",
    "car",
    "motorcycle",
    "bus",
    "truck",
    "bicycle",
    "dog",
    "cat",
    "bird"
}


def detect_objects(source):

    camera = cv2.VideoCapture(source)

    if not camera.isOpened():
        print("[ERROR] Unable to open video source")
        return

    print("[INFO] CloudVision AI Monitoring Started")
    print("[INFO] Press Q to stop")

    while True:

        success, frame = camera.read()

        if not success:
            print("[INFO] Video completed")
            break

        # Perform YOLO detection
        results = model.predict(
            frame,
            conf=0.35,
            imgsz=640,
            verbose=False
        )

        detected_objects = set()

        # Read detection results
        for result in results:

            for box in result.boxes:

                class_id = int(box.cls[0])

                object_name = model.names[class_id]

                confidence = float(box.conf[0])

                if object_name in TARGET_OBJECTS:

                    detected_objects.add(object_name)

                    print(
                        f"[DETECTED] {object_name} "
                        f"| Confidence: {confidence:.2f}"
                    )

        # Draw detection boxes
        annotated_frame = results[0].plot()

        # Display system status
        if detected_objects:

            status = "IMPORTANT ACTIVITY DETECTED"

            color = (0, 0, 255)

        else:

            status = "MONITORING"

            color = (0, 255, 0)

        cv2.putText(
            annotated_frame,
            status,
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            color,
            2
        )

        cv2
        
        .imshow(
            "CloudVision - AI Object Detection",
            annotated_frame
        )

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    camera.release()
    cv2.destroyAllWindows()

    print("[INFO] AI Monitoring Stopped")


if __name__ == "__main__":

    # Default: laptop webcam
    source = 0

    # Optional: use a video file
    if len(sys.argv) > 1:
        source = sys.argv[1]

    detect_objects(source)
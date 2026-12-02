import cv2
import os

os.makedirs("videos", exist_ok=True)

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("[ERROR] Camera not available")
    exit()

width = int(camera.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(camera.get(cv2.CAP_PROP_FRAME_HEIGHT))

fourcc = cv2.VideoWriter_fourcc(*"mp4v")

output = cv2.VideoWriter(
    "videos/sample.mp4",
    fourcc,
    20.0,
    (width, height)
)

print("[INFO] Recording started")
print("[INFO] Press Q to stop recording")

while True:

    success, frame = camera.read()

    if not success:
        break

    output.write(frame)

    cv2.imshow("CloudVision Recording", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

camera.release()
output.release()
cv2.destroyAllWindows()

print("[SUCCESS] Video saved in videos/sample.mp4")
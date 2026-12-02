import cv2

def start_camera():

    # Connect to laptop webcam
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("[ERROR] Camera could not be opened!")
        return

    print("[INFO] CloudVision Camera Started")
    print("[INFO] Press Q to stop the camera")

    while True:

        # Capture video frame
        success, frame = camera.read()

        if not success:
            print("[ERROR] Unable to capture frame")
            break

        # Display camera footage
        cv2.imshow("CloudVision - CCTV Monitoring", frame)

        # Press Q to exit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Release camera
    camera.release()

    # Close all windows
    cv2.destroyAllWindows()

    print("[INFO] Camera Stopped")


if __name__ == "__main__":
    start_camera()
import cv2

def detect_motion(video_source):

    camera = cv2.VideoCapture(video_source)

    if not camera.isOpened():
        print("[ERROR] Unable to open video source")
        return

    # Background subtraction
    background = cv2.createBackgroundSubtractorMOG2(
        history=500,
        varThreshold=40,
        detectShadows=True
    )

    print("[INFO] CloudVision Motion Detection Started")
    print("[INFO] Press Q to stop")

    while True:

        success, frame = camera.read()

        if not success:
            print("[INFO] Video completed")
            break

        # Resize frame
        frame = cv2.resize(frame, (640, 480))

        # Apply background subtraction
        mask = background.apply(frame)

        # Remove small noise
        _, mask = cv2.threshold(
            mask, 200, 255, cv2.THRESH_BINARY
        )

        # Find contours
        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        motion_detected = False

        for contour in contours:

            area = cv2.contourArea(contour)

            if area > 1000:

                motion_detected = True

                x, y, w, h = cv2.boundingRect(contour)

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

        # Display motion status
        if motion_detected:

            status = "MOTION DETECTED"

            cv2.putText(
                frame,
                status,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                2
            )

        else:

            status = "NO MOTION"

            cv2.putText(
                frame,
                status,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

        cv2.imshow("CloudVision - Motion Detection", frame)

        cv2.imshow("Motion Mask", mask)

        if cv2.waitKey(25) & 0xFF == ord('q'):
            break

    camera.release()
    cv2.destroyAllWindows()

    print("[INFO] Motion Detection Stopped")


if __name__ == "__main__":

    # Use webcam
    detect_motion(0)

    # To test a recorded video instead, use:
    # detect_motion("videos/sample.mp4")
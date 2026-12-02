import cv2
import os

def play_video(video_path):

    # Check whether video exists
    if not os.path.exists(video_path):
        print("[ERROR] Video file does not exist!")
        print("[PATH]", os.path.abspath(video_path))
        return

    # Open video
    video = cv2.VideoCapture(video_path, cv2.CAP_FFMPEG)

    if not video.isOpened():
        print("[ERROR] Unable to open video file!")
        return

    print("[INFO] Video opened successfully!")

    fps = video.get(cv2.CAP_PROP_FPS)
    total_frames = video.get(cv2.CAP_PROP_FRAME_COUNT)

    print("FPS:", fps)
    print("Total Frames:", total_frames)

    while True:

        success, frame = video.read()

        if not success:
            print("[INFO] Video playback completed")
            break

        cv2.imshow("CloudVision - CCTV Video", frame)

        if cv2.waitKey(25) & 0xFF == ord('q'):
            break

    video.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":

    video_path = "videos/sample.mp4"

    play_video(video_path)
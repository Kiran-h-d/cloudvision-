import os
import time
import subprocess
import sys

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ORIGINAL_FOLDER = os.path.join(
    PROJECT_DIR, "videos", "original"
)

PROCESSED_FOLDER = os.path.join(
    PROJECT_DIR, "reports", "processed_recordings"
)

PIPELINE_SCRIPT = os.path.join(
    PROJECT_DIR, "pipeline", "live_pipeline.py"
)

CHECK_INTERVAL = 10
RETRY_INTERVAL = 30

os.makedirs(PROCESSED_FOLDER, exist_ok=True)


def get_recordings():
    if not os.path.exists(ORIGINAL_FOLDER):
        return []

    return [
        os.path.join(ORIGINAL_FOLDER, file)
        for file in os.listdir(ORIGINAL_FOLDER)
        if file.lower().endswith(".mp4")
    ]


def is_processed(video_path):
    filename = os.path.basename(video_path)
    marker = os.path.join(
        PROCESSED_FOLDER, filename + ".done"
    )
    return os.path.exists(marker)


def run_pipeline():
    print("\n[INFO] Starting CloudVision processing pipeline...")

    result = subprocess.run(
        [sys.executable, PIPELINE_SCRIPT],
        cwd=PROJECT_DIR
    )

    if result.returncode == 0:
        print("[SUCCESS] Pipeline execution completed.")
    else:
        print("[WARNING] Pipeline execution failed. Will retry later.")


def main():
    print("=" * 55)
    print(" CLOUDVISION AUTOMATIC CCTV MONITORING")
    print("=" * 55)

    print("[INFO] Watching folder:", ORIGINAL_FOLDER)
    print("[INFO] Checking every", CHECK_INTERVAL, "seconds.")
    print("[INFO] Press CTRL+C to stop.")

    previous_sizes = {}
    last_attempt = {}

    try:
        while True:
            recordings = get_recordings()
            ready_recording_found = False

            for video_path in recordings:
                filename = os.path.basename(video_path)

                if is_processed(video_path):
                    continue

                try:
                    current_size = os.path.getsize(video_path)
                except OSError:
                    continue

                if current_size == 0:
                    continue

                if previous_sizes.get(filename) == current_size:
                    ready_recording_found = True
                else:
                    previous_sizes[filename] = current_size
                    print("[INFO] New or updating recording:", filename)

            if ready_recording_found:
                now = time.time()

                retry_allowed = any(
                    not is_processed(path)
                    and now - last_attempt.get(
                        os.path.basename(path), 0
                    ) >= RETRY_INTERVAL
                    and previous_sizes.get(os.path.basename(path))
                    == os.path.getsize(path)
                    for path in recordings
                    if os.path.exists(path)
                )

                if retry_allowed:
                    for path in recordings:
                        if not is_processed(path):
                            last_attempt[
                                os.path.basename(path)
                            ] = now

                    run_pipeline()

            time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:
        print("\n[INFO] Automatic monitoring stopped.")


if __name__ == "__main__":
    main()
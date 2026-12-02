import os
import glob
import subprocess
import sys

# Project directory
PROJECT_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

ORIGINAL_FOLDER = os.path.join(
    PROJECT_DIR, "videos", "original"
)

EVENT_FOLDER = os.path.join(
    PROJECT_DIR, "videos", "events"
)

COMPRESSED_FOLDER = os.path.join(
    PROJECT_DIR, "videos", "compressed"
)

PROCESSED_FOLDER = os.path.join(
    PROJECT_DIR, "reports", "processed_recordings"
)

# Import storage manager
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from storage_manager import is_already_uploaded

# Create required folders
os.makedirs(ORIGINAL_FOLDER, exist_ok=True)
os.makedirs(EVENT_FOLDER, exist_ok=True)
os.makedirs(COMPRESSED_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)


def run_script(script, *args):

    command = [
        sys.executable,
        os.path.join(PROJECT_DIR, script),
        *args
    ]

    result = subprocess.run(
        command,
        cwd=PROJECT_DIR
    )

    return result.returncode == 0


def process_recording(video_path):

    filename = os.path.basename(video_path)

    video_name = os.path.splitext(filename)[0]

    print("\n==========================================")
    print("CLOUDVISION CCTV PROCESSING")
    print("==========================================")
    print("[INFO] Recording:", filename)

    # STEP 1: AI OBJECT DETECTION
    print("\n[STEP 1] AI OBJECT DETECTION")

    success = run_script(
        "detection/event_detector.py",
        os.path.relpath(video_path, PROJECT_DIR)
    )

    if not success:
        print("[ERROR] AI detection failed.")
        return False

    # STEP 2: FIND GENERATED EVENT CLIPS
    event_pattern = os.path.join(
        EVENT_FOLDER,
        video_name + "_EVENT_*.mp4"
    )

    event_files = glob.glob(event_pattern)

    if not event_files:
        print("[INFO] No events detected in this recording.")
        return True

    print("[SUCCESS] Events found:", len(event_files))

    # STEP 3: PROCESS EACH EVENT
    for event_path in event_files:

        event_name = os.path.basename(event_path)

        print("\n------------------------------------------")
        print("[INFO] Processing event:", event_name)

        # Check duplicate upload
        if is_already_uploaded(event_name):
            print("[SKIPPED] Event already uploaded:", event_name)
            continue

        # STEP 3A: VIDEO COMPRESSION
        print("\n[STEP 2] VIDEO COMPRESSION")

        success = run_script(
            "compression/video_compressor.py",
            os.path.relpath(event_path, PROJECT_DIR)
        )

        if not success:
            print("[ERROR] Compression failed:", event_name)
            return False

        compressed_path = os.path.join(
            COMPRESSED_FOLDER,
            event_name.replace(".mp4", "_compressed.mp4")
        )

        if not os.path.exists(compressed_path):
            print("[ERROR] Compressed file not found.")
            return False

        # STEP 3B: STORAGE COST REPORT
        print("\n[STEP 3] STORAGE COST OPTIMIZATION")

        success = run_script(
            "pipeline/storage_manager.py",
            os.path.relpath(event_path, PROJECT_DIR),
            os.path.relpath(compressed_path, PROJECT_DIR)
        )

        if not success:
            print("[ERROR] Storage report generation failed.")
            return False

        # STEP 3C: CLOUD UPLOAD
        print("\n[STEP 4] BACKBLAZE B2 CLOUD UPLOAD")

        success = run_script(
            "cloud/b2_upload.py",
            os.path.relpath(compressed_path, PROJECT_DIR)
        )

        if not success:
            print("[ERROR] Cloud upload failed:", event_name)
            return False

        # STEP 3D: UPDATE UPLOAD TRACKING
        from storage_manager import mark_uploaded

        mark_uploaded(event_name)

        print("[SUCCESS] Event processing completed:", event_name)

    return True


def main():

    print("\n")
    print("==========================================")
    print(" CLOUDVISION LIVE PROCESSING PIPELINE")
    print("==========================================")

    recordings = sorted(
        glob.glob(
            os.path.join(ORIGINAL_FOLDER, "*.mp4")
        )
    )

    if not recordings:
        print("[INFO] No CCTV recordings found.")
        return

    print("[INFO] CCTV recordings found:", len(recordings))

    failed_recordings = []

    for video_path in recordings:

        filename = os.path.basename(video_path)

        marker = os.path.join(
            PROCESSED_FOLDER,
            filename + ".done"
        )

        if os.path.exists(marker):
            print("\n[SKIPPED] Recording already processed:", filename)
            continue

        success = process_recording(video_path)

        if success:

            with open(marker, "w") as file:
                file.write("SUCCESS")

            print("\n[SUCCESS] Recording processing completed:", filename)

        else:

            failed_recordings.append(filename)

            print("\n[ERROR] Recording processing failed:", filename)

    print("\n==========================================")
    print(" CLOUDVISION PIPELINE SUMMARY")
    print("==========================================")

    print("[INFO] Total recordings:", len(recordings))
    print("[INFO] Failed recordings:", len(failed_recordings))

    if failed_recordings:
        print("[WARNING] Failed files:")

        for filename in failed_recordings:
            print(" -", filename)

    else:
        print("[SUCCESS] All recordings processed successfully.")

    print("\nCLOUDVISION PIPELINE FINISHED.")


if __name__ == "__main__":
    main()
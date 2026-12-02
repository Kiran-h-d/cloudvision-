import os
import sys
import subprocess
from pathlib import Path

from storage_manager import (
    is_already_uploaded,
    save_event_report,
    mark_uploaded
)
PROJECT_DIR = Path(__file__).resolve().parent.parent

EVENT_FOLDER = PROJECT_DIR / "videos" / "events"
COMPRESSED_FOLDER = PROJECT_DIR / "videos" / "compressed"


def run_command(description, command):

    print("\n" + "=" * 50)
    print(description)
    print("=" * 50)

    result = subprocess.run(command, cwd=PROJECT_DIR)

    if result.returncode != 0:
        print(f"[ERROR] {description} failed.")
        return False

    return True


def main():

    print("\nCLOUDVISION EVENT PROCESSING PIPELINE")

    # Step 1: Run AI event detection
    success = run_command(
        "AI EVENT DETECTION",
        [
            sys.executable,
            "detection/event_detector.py"
        ]
    )

    if not success:
        return

    # Step 2: Find generated event videos
    events = list(EVENT_FOLDER.glob("EVENT_*.mp4"))

    if not events:
        print("[INFO] No event videos found.")
        return

    print(f"\n[INFO] Found {len(events)} event videos.")

    COMPRESSED_FOLDER.mkdir(parents=True, exist_ok=True)

    # Step 3: Process each event
    for event in events:

        compressed = COMPRESSED_FOLDER / (
            event.stem + "_compressed.mp4"
        )

        print(f"\n[INFO] Processing: {event.name}")

        # Check duplicate uploads
        if is_already_uploaded(event.name):
            print("[SKIPPED] Event already uploaded:", event.name)
            continue

        # Compress event video
        success = run_command(
            "EVENT VIDEO COMPRESSION",
            [
                sys.executable,
                "compression/video_compressor.py",
                str(event)
            ]
        )

        if not success:
            continue

        if not compressed.exists():
            print("[ERROR] Compressed file not found.")
            continue

        # Generate storage report
        save_event_report(
            event.name,
            str(event),
            str(compressed)
        )

        # Upload to Backblaze B2
        upload_success = run_command(
            "BACKBLAZE B2 EVENT UPLOAD",
            [
                sys.executable,
                "cloud/b2_upload.py",
                str(compressed)
            ]
        )

        if upload_success:
            mark_uploaded(event.name)
        else:
            print("[ERROR] Upload failed. Event not marked as uploaded.")

    print("\n========== CLOUDVISION PIPELINE FINISHED ==========")


if __name__ == "__main__":
    main()
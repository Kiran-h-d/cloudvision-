import os
import subprocess
import sys

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ORIGINAL_VIDEO = os.path.join(
    PROJECT_DIR, "videos", "sample.mp4"
)

COMPRESSED_VIDEO = os.path.join(
    PROJECT_DIR, "videos", "compressed",
    "sample_compressed.mp4"
)


def run_step(description, command):

    print("\n" + "=" * 50)
    print(description)
    print("=" * 50)

    result = subprocess.run(
        command,
        cwd=PROJECT_DIR
    )

    if result.returncode != 0:
        print(f"\nERROR: {description} failed.")
        sys.exit(1)

    print(f"\nSUCCESS: {description} completed.")


def main():

    print("\n CLOUDVISION AUTOMATED PIPELINE")

    if not os.path.isfile(ORIGINAL_VIDEO):
        print("ERROR: videos/sample.mp4 was not found.")
        return

    # Step 1: Compress video
    run_step(
        "VIDEO COMPRESSION",
        [
            sys.executable,
            "compression/video_compressor.py",
            ORIGINAL_VIDEO
        ]
    )

    if not os.path.isfile(COMPRESSED_VIDEO):
        print("ERROR: Compressed video was not created.")
        return

    # Step 2: Calculate storage savings
    run_step(
        "STORAGE COST OPTIMIZATION",
        [
            sys.executable,
            "cost_optimizer/storage_optimizer.py"
        ]
    )

    # Step 3: Upload compressed video to Backblaze B2
    run_step(
        "BACKBLAZE B2 CLOUD UPLOAD",
        [
            sys.executable,
            "cloud/b2_upload.py",
            COMPRESSED_VIDEO
        ]
    )

    print("\n" + "=" * 50)
    print("CLOUDVISION PIPELINE COMPLETED SUCCESSFULLY!")
    print("=" * 50)


if __name__ == "__main__":
    main()
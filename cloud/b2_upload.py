import os
import sys
import boto3
from dotenv import load_dotenv

load_dotenv()

KEY_ID = os.getenv("B2_KEY_ID")
APPLICATION_KEY = os.getenv("B2_APPLICATION_KEY")
BUCKET_NAME = os.getenv("B2_BUCKET_NAME")
ENDPOINT = os.getenv("B2_ENDPOINT")


def upload_video(file_path):

    if not os.path.exists(file_path):
        print("[ERROR] Video file not found!")
        return

    if not all([KEY_ID, APPLICATION_KEY, BUCKET_NAME, ENDPOINT]):
        print("[ERROR] Missing B2 credentials in .env")
        return

    try:
        s3 = boto3.client(
            "s3",
            endpoint_url=ENDPOINT,
            aws_access_key_id=KEY_ID,
            aws_secret_access_key=APPLICATION_KEY,
        )

        filename = os.path.basename(file_path)

        print("[INFO] Uploading video to Backblaze B2...")

        s3.upload_file(file_path, BUCKET_NAME, filename)

        print("[SUCCESS] Video uploaded!")
        print(f"[INFO] File: {filename}")
        print(f"[INFO] Bucket: {BUCKET_NAME}")

    except Exception as error:
        print("[ERROR] Upload failed:", error)


if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("Usage: python cloud/b2_upload.py <video_path>")
    else:
        upload_video(sys.argv[1])
        
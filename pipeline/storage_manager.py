import os
import csv
import sys
from datetime import datetime

REPORT_FILE = "reports/event_storage_report.csv"
TRACKING_FILE = "reports/upload_tracking.csv"

# Illustrative storage rate; not a verified current B2 price.
STORAGE_PRICE_PER_GB = 0.006


def get_file_size(path):
    return os.path.getsize(path) / (1024 * 1024)


def is_already_uploaded(filename):

    if not os.path.exists(TRACKING_FILE):
        return False

    with open(TRACKING_FILE, "r", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row.get("Event_Name") == filename:
                return True

    return False


def save_event_report(event_name, original, compressed):

    os.makedirs("reports", exist_ok=True)

    original_mb = get_file_size(original)
    compressed_mb = get_file_size(compressed)

    saved_mb = original_mb - compressed_mb

    savings = (
        (saved_mb / original_mb) * 100
        if original_mb > 0 else 0
    )

    monthly_cost = (
        (compressed_mb / 1024) * STORAGE_PRICE_PER_GB
    )

    file_exists = os.path.exists(REPORT_FILE)

    with open(REPORT_FILE, "a", newline="") as file:

        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "Timestamp",
                "Event_Name",
                "Original_MB",
                "Compressed_MB",
                "Saved_MB",
                "Savings_Percentage",
                "Estimated_Monthly_Cost_USD"
            ])

        writer.writerow([
            datetime.now().isoformat(),
            event_name,
            round(original_mb, 2),
            round(compressed_mb, 2),
            round(saved_mb, 2),
            round(savings, 2),
            round(monthly_cost, 8)
        ])

    print("[SUCCESS] Event storage report saved.")

    return original_mb, compressed_mb, saved_mb, savings


def mark_uploaded(filename):

    os.makedirs("reports", exist_ok=True)

    file_exists = os.path.exists(TRACKING_FILE)

    with open(TRACKING_FILE, "a", newline="") as file:

        writer = csv.writer(file)

        if not file_exists:
            writer.writerow(["Event_Name", "Upload_Status"])

        writer.writerow([filename, "SUCCESS"])

    print("[SUCCESS] Upload tracking updated.")


# Command-line interface
if __name__ == "__main__":

    if len(sys.argv) != 3:
        print(
            "Usage: python pipeline/storage_manager.py "
            "<original_video> <compressed_video>"
        )
        sys.exit(1)

    original_video = sys.argv[1]
    compressed_video = sys.argv[2]

    if not os.path.exists(original_video):
        print("[ERROR] Original video not found.")
        sys.exit(1)

    if not os.path.exists(compressed_video):
        print("[ERROR] Compressed video not found.")
        sys.exit(1)

    save_event_report(
        os.path.basename(original_video),
        original_video,
        compressed_video
    )
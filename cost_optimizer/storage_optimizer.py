import os
import csv
from datetime import datetime

# Estimated B2 storage pricing (USD per GB/month)
STORAGE_PRICE_PER_GB = 0.006

def calculate_storage(original_file, compressed_file):

    if not os.path.exists(original_file):
        print("[ERROR] Original video not found!")
        return

    if not os.path.exists(compressed_file):
        print("[ERROR] Compressed video not found!")
        return

    original_size = os.path.getsize(original_file)
    compressed_size = os.path.getsize(compressed_file)

    if original_size == 0:
        print("[ERROR] Original file is empty!")
        return

    original_mb = original_size / (1024 * 1024)
    compressed_mb = compressed_size / (1024 * 1024)

    saved_mb = original_mb - compressed_mb

    savings_percentage = (saved_mb / original_mb) * 100

    original_gb = original_size / (1024 ** 3)
    compressed_gb = compressed_size / (1024 ** 3)

    original_cost = original_gb * STORAGE_PRICE_PER_GB
    compressed_cost = compressed_gb * STORAGE_PRICE_PER_GB

    cost_saved = original_cost - compressed_cost

    print("\n========== CLOUDVISION STORAGE REPORT ==========")

    print(f"Original Video Size   : {original_mb:.2f} MB")
    print(f"Compressed Video Size : {compressed_mb:.2f} MB")
    print(f"Storage Saved        : {saved_mb:.2f} MB")
    print(f"Compression Savings  : {savings_percentage:.2f}%")

    print("\n========== ESTIMATED MONTHLY COST ==========")

    print(f"Original Cost        : ${original_cost:.6f}")
    print(f"Compressed Cost      : ${compressed_cost:.6f}")
    print(f"Estimated Savings    : ${cost_saved:.6f}")

    save_report(
        original_mb,
        compressed_mb,
        saved_mb,
        savings_percentage,
        original_cost,
        compressed_cost,
        cost_saved
    )


def save_report(
    original_mb,
    compressed_mb,
    saved_mb,
    savings_percentage,
    original_cost,
    compressed_cost,
    cost_saved
):

    os.makedirs("reports", exist_ok=True)

    report_file = "reports/storage_report.csv"

    file_exists = os.path.exists(report_file)

    with open(report_file, "a", newline="") as file:

        writer = csv.writer(file)

        if not file_exists:

            writer.writerow([
                "Timestamp",
                "Original_MB",
                "Compressed_MB",
                "Saved_MB",
                "Savings_Percentage",
                "Original_Cost_USD",
                "Compressed_Cost_USD",
                "Cost_Saved_USD"
            ])

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            round(original_mb, 2),
            round(compressed_mb, 2),
            round(saved_mb, 2),
            round(savings_percentage, 2),
            round(original_cost, 6),
            round(compressed_cost, 6),
            round(cost_saved, 6)
        ])

    print("\n[SUCCESS] Report saved to reports/storage_report.csv")


if __name__ == "__main__":

    original_video = "videos/sample.mp4"
    compressed_video = "videos/compressed/sample_compressed.mp4"

    calculate_storage(original_video, compressed_video)
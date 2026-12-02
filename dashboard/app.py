from flask import Flask, render_template, jsonify
import os
import csv

app = Flask(__name__)

# ==========================================
# PROJECT DIRECTORIES
# ==========================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

REPORT_DIR = os.path.join(BASE_DIR, "reports")

VIDEO_DIR = os.path.join(BASE_DIR, "videos")
ORIGINAL_DIR = os.path.join(VIDEO_DIR, "original")
EVENT_DIR = os.path.join(VIDEO_DIR, "events")
COMPRESSED_DIR = os.path.join(VIDEO_DIR, "compressed")

PROCESSED_DIR = os.path.join(
    REPORT_DIR, "processed_recordings"
)

# ==========================================
# REPORT FILES
# ==========================================

REPORT_FILE = os.path.join(
    REPORT_DIR, "storage_report.csv"
)

EVENT_REPORT = os.path.join(
    REPORT_DIR, "event_storage_report.csv"
)

UPLOAD_REPORT = os.path.join(
    REPORT_DIR, "upload_tracking.csv"
)

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def read_csv(path):

    if not os.path.exists(path):
        return []

    try:
        with open(path, "r", newline="", encoding="utf-8-sig") as file:
            return list(csv.DictReader(file))

    except Exception as error:
        print("[ERROR] CSV reading failed:", error)
        return []


def safe_float(value):

    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0


def count_files(folder, extension=".mp4"):

    if not os.path.exists(folder):
        return 0

    return sum(
        1 for file in os.listdir(folder)
        if file.lower().endswith(extension)
    )


def get_latest_file(folder):

    if not os.path.exists(folder):
        return "No recordings found"

    files = [
        file for file in os.listdir(folder)
        if file.lower().endswith(".mp4")
    ]

    if not files:
        return "No recordings found"

    files.sort(
        key=lambda file: os.path.getmtime(
            os.path.join(folder, file)
        ),
        reverse=True
    )

    return files[0]


# ==========================================
# DASHBOARD DATA
# ==========================================

def get_storage_data():

    data = {

        "original": 0,
        "compressed": 0,
        "saved": 0,
        "savings": 0,
        "cost": 0,

        "events": 0,
        "uploaded": 0,

        "total_event_saved": 0,

        "total_recordings": 0,
        "processed_recordings": 0,
        "pending_recordings": 0,

        "event_files": 0,
        "compressed_files": 0,

        "latest_recording": "No recordings found",
        "latest_event": "No events found",

        "history": [],
        "event_history": [],
        "upload_history": []

    }

    # ======================================
    # STORAGE REPORT
    # ======================================

    rows = read_csv(REPORT_FILE)

    if rows:

        latest = rows[-1]

        data["original"] = safe_float(
            latest.get("Original_MB")
        )

        data["compressed"] = safe_float(
            latest.get("Compressed_MB")
        )

        data["saved"] = safe_float(
            latest.get("Saved_MB")
        )

        data["savings"] = safe_float(
            latest.get("Savings_Percentage")
        )

        data["cost"] = safe_float(
            latest.get("Compressed_Cost_USD")
        )

        for row in rows[-10:]:

            data["history"].append({

                "date": row.get("Timestamp", ""),

                "original": safe_float(
                    row.get("Original_MB")
                ),

                "compressed": safe_float(
                    row.get("Compressed_MB")
                ),

                "saved": safe_float(
                    row.get("Saved_MB")
                ),

                "cost": safe_float(
                    row.get("Compressed_Cost_USD")
                )

            })

    # ======================================
    # EVENT STORAGE REPORT
    # ======================================

    event_rows = read_csv(EVENT_REPORT)

    data["events"] = len(event_rows)

    if event_rows:

        data["total_event_saved"] = sum(
            safe_float(row.get("Saved_MB"))
            for row in event_rows
        )

        for row in event_rows[-10:]:

            data["event_history"].append({

                "name": row.get("Event_Name", ""),

                "original": safe_float(
                    row.get("Original_MB")
                ),

                "compressed": safe_float(
                    row.get("Compressed_MB")
                ),

                "saved": safe_float(
                    row.get("Saved_MB")
                ),

                "savings": safe_float(
                    row.get("Savings_Percentage")
                )

            })

    # ======================================
    # CLOUD UPLOAD REPORT
    # ======================================

    upload_rows = read_csv(UPLOAD_REPORT)

    data["uploaded"] = sum(
        1 for row in upload_rows
        if row.get("Upload_Status") == "SUCCESS"
    )

    for row in upload_rows[-10:]:

        data["upload_history"].append({

            "name": row.get("Event_Name", ""),

            "status": row.get("Upload_Status", "UNKNOWN")

        })

    # ======================================
    # VIDEO FILE COUNTS
    # ======================================

    data["total_recordings"] = count_files(
        ORIGINAL_DIR
    )

    data["event_files"] = count_files(
        EVENT_DIR
    )

    data["compressed_files"] = count_files(
        COMPRESSED_DIR
    )

    # ======================================
    # PROCESSED RECORDINGS
    # ======================================

    if os.path.exists(PROCESSED_DIR):

        data["processed_recordings"] = len([
            file for file in os.listdir(PROCESSED_DIR)
            if file.endswith(".done")
        ])

    data["pending_recordings"] = max(
        0,
        data["total_recordings"] -
        data["processed_recordings"]
    )

    # ======================================
    # LATEST RECORDING AND EVENT
    # ======================================

    data["latest_recording"] = get_latest_file(
        ORIGINAL_DIR
    )

    data["latest_event"] = get_latest_file(
        EVENT_DIR
    )

    return data


# ==========================================
# MAIN DASHBOARD
# ==========================================

@app.route("/")
def home():

    data = get_storage_data()

    return render_template(
        "index.html",
        data=data
    )


# ==========================================
# REAL-TIME DASHBOARD API
# ==========================================

@app.route("/api/dashboard")
def dashboard_api():

    data = get_storage_data()

    return jsonify(data)


# ==========================================
# HEALTH CHECK
# ==========================================

@app.route("/health")
def health():

    return jsonify({

        "status": "online",

        "application": "CloudVision",

        "message": "Dashboard is running successfully"

    })


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
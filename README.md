# CloudVision
### AI-Powered Intelligent CCTV Storage Optimization and Cost Management System

## Project Overview

CloudVision is an intelligent CCTV storage optimization system that reduces video storage requirements using AI-based object detection, event-based video recording and video compression.

The system processes CCTV recordings, identifies relevant events using YOLO, generates event clips, compresses videos and uploads optimized recordings to Backblaze B2 cloud storage.

It also provides a web dashboard to monitor recordings, events, storage savings and cloud uploads.

## Key Features

- CCTV video recording using OpenCV.
- AI-based object detection using YOLO.
- Event-based video clip generation.
- Video compression using FFmpeg.
- Storage usage and cost estimation.
- Cloud storage integration using Backblaze B2.
- Automatic CCTV recording monitoring.
- Flask-based monitoring dashboard.
- CSV-based reports and upload tracking.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| OpenCV | CCTV video processing |
| YOLO | AI object detection |
| FFmpeg | Video compression |
| Flask | Web dashboard |
| Backblaze B2 | Cloud storage |
| Boto3 | Cloud upload integration |
| HTML, CSS, JavaScript | Dashboard interface |
| Chart.js | Data visualization |

## System Architecture

CCTV Camera / Video Input  
↓  
Video Recording  
↓  
YOLO Object Detection  
↓  
Event Clip Generation  
↓  
FFmpeg Video Compression  
↓  
Storage Optimization and Cost Estimation  
↓  
Backblaze B2 Cloud Upload  
↓  
Flask Dashboard and Reports

## Project Structure

```text
cloudvision/
├── camera/
├── detection/
├── recording/
├── compression/
├── cost_optimizer/
├── cloud/
├── dashboard/
│   ├── app.py
│   ├── templates/
│   └── static/
├── pipeline/
├── videos/
│   ├── original/
│   ├── compressed/
│   └── events/
├── reports/
├── .env
├── .gitignore
└── README.md
```

## Installation

1. Clone the repository.

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Navigate to the project folder.

```bash
cd cloudvision
```

3. Create a virtual environment.

```bash
python -m venv venv
```

4. Activate the environment on Windows.

```powershell
venv\Scripts\activate
```

5. Install dependencies.

```bash
pip install opencv-python ultralytics flask boto3 python-dotenv
```

6. Install FFmpeg and ensure it is available in your system PATH.

7. Configure your Backblaze B2 credentials in a local `.env` file. Never upload this file to GitHub.

## Running the Project

Start automatic CCTV monitoring:

```bash
python pipeline/auto_monitor.py
```

Start the dashboard in another terminal:

```bash
python dashboard/app.py
```

Open the dashboard:

```text
http://127.0.0.1:5000/
```

## Sample Results

Example compression result:

| Metric | Result |
|---|---:|
| Original video size | 1.29 MB |
| Compressed video size | 0.44 MB |
| Storage reduction | 66.38% |
| Cloud upload | Successful |

Results depend on the input video and compression settings.

## Future Enhancements

- Real-time CCTV streaming.
- Advanced suspicious activity detection.
- Multiple camera management.
- Cloud storage lifecycle automation.
- Email and mobile notifications.
- Advanced analytics and reporting.

## Project Objective

To develop an intelligent and cost-effective CCTV storage solution that reduces unnecessary video storage while preserving important event recordings through AI-based processing and cloud integration.

## Author

Developed as an academic engineering project.
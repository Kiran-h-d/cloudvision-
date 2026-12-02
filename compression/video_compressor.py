import subprocess
import os
import sys

def compress_video(input_file):

    if not os.path.exists(input_file):
        print("[ERROR] Input video not found!")
        return

    os.makedirs("videos/compressed", exist_ok=True)

    filename = os.path.basename(input_file)
    output_file = os.path.join(
        "videos/compressed",
        filename.replace(".mp4", "_compressed.mp4")
    )

    command = [
        "ffmpeg",
        "-i", input_file,
        "-vcodec", "libx264",
        "-crf", "28",
        "-preset", "medium",
        "-acodec", "aac",
        "-y",
        output_file
    ]

    print("[INFO] Compressing CCTV video...")

    try:
        subprocess.run(command, check=True)

        original_size = os.path.getsize(input_file) / (1024 * 1024)
        compressed_size = os.path.getsize(output_file) / (1024 * 1024)

        savings = (1 - compressed_size / original_size) * 100

        print("\n[SUCCESS] Compression completed!")
        print(f"Original size: {original_size:.2f} MB")
        print(f"Compressed size: {compressed_size:.2f} MB")
        print(f"Storage saved: {savings:.2f}%")

    except subprocess.CalledProcessError:
        print("[ERROR] FFmpeg compression failed!")

if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("Usage: python compression/video_compressor.py <video_path>")
    else:
        compress_video(sys.argv[1])
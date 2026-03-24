"""
功能完整说明：
此脚本会扫描用户输入的根目录，生成视频缩略图拼图以及 HTML 页面，方便浏览、播放、查看截图，并在 HTML 页面中点击按钮直接打开视频所在目录（通过系统文件管理器）。

修正：
防止每次运行都下载 ffmpeg：先检查本地缓存目录 ffmpeg_bin 中是否存在 ffmpeg 可执行文件，若存在则直接使用，不再重复下载。
"""

import os
import subprocess
import sys
import urllib.request
import zipfile
from PIL import Image
import platform

VIDEO_EXT = ['.mp4', '.avi', '.mkv', '.mov', '.flv']
FFMPEG_URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
FFMPEG_DIR = os.path.join(os.getcwd(), "ffmpeg_bin")
FFMPEG_PATH = None
FFPROBE_PATH = None

def detect_ffmpeg_paths():
    global FFMPEG_PATH, FFPROBE_PATH
    for root, dirs, files in os.walk(FFMPEG_DIR):
        for f in files:
            if f.lower() == "ffmpeg.exe" or f == "ffmpeg":
                FFMPEG_PATH = os.path.join(root, f)
            if f.lower() == "ffprobe.exe" or f == "ffprobe":
                FFPROBE_PATH = os.path.join(root, f)

def create_open_script(path):
    system = platform.system()
    script_path = os.path.join(os.path.dirname(path), "open_dir.bat" if system == "Windows" else "open_dir.sh")
    if system == "Windows":
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(f'start explorer "{os.path.dirname(path)}"\n')
    else:
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(f'xdg-open "{os.path.dirname(path)}"\n')
    return os.path.basename(script_path)

def download_with_progress(url, output_path):
    def reporthook(block_num, block_size, total_size):
        downloaded = block_num * block_size
        percent = downloaded / total_size * 100 if total_size > 0 else 0
        sys.stdout.write(f"\r下载进度: {percent:.2f}%")
        sys.stdout.flush()
    urllib.request.urlretrieve(url, output_path, reporthook)
    print("\n下载完成")

def ensure_ffmpeg():
    if not os.path.exists(FFMPEG_DIR):
        os.makedirs(FFMPEG_DIR)
    detect_ffmpeg_paths()
    if FFMPEG_PATH and FFPROBE_PATH:
        return
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["ffprobe", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        print("未检测到 ffmpeg，正在下载...")
        zip_path = os.path.join(os.getcwd(), "ffmpeg.zip")
        download_with_progress(FFMPEG_URL, zip_path)
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(FFMPEG_DIR)
        os.remove(zip_path)
        detect_ffmpeg_paths()

def get_video_screenshots(video_path, shots=9):
    output_dir = os.path.splitext(video_path)[0] + "_frames"
    os.makedirs(output_dir, exist_ok=True)
    cmd_duration = [FFPROBE_PATH, "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", video_path]
    duration = float(subprocess.check_output(cmd_duration).decode().strip())
    timestamps = [(duration / shots) * i for i in range(shots)]
    frame_files = []
    for idx, t in enumerate(timestamps):
        frame_file = os.path.join(output_dir, f"frame_{idx+1}.jpg")
        cmd_capture = [FFMPEG_PATH, "-ss", str(t), "-i", video_path, "-frames:v", "1", "-q:v", "2", frame_file, "-y"]
        subprocess.run(cmd_capture, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        frame_files.append(frame_file)
    return frame_files

def make_contact_sheet(frame_files, grid=(3,3)):
    images = [Image.open(f) for f in frame_files if os.path.exists(f)]
    if not images:
        return None
    w, h = images[0].size
    contact = Image.new('RGB', (w * grid[0], h * grid[1]))
    for idx, img in enumerate(images):
        x = (idx % grid[0]) * w
        y = (idx // grid[0]) * h
        contact.paste(img, (x, y))
    return contact

def process_directory(root_dir):
    ensure_ffmpeg()
    for current_dir, subdirs, files in os.walk(root_dir):
        video_files = [f for f in files if os.path.splitext(f)[1].lower() in VIDEO_EXT]
        html_lines = ["<html><head><meta charset='utf-8'><style>",
            "body { font-family: Arial, sans-serif; background:#f8f8f8; padding:20px;}",
            "button {margin:5px; padding:8px 12px; border:none; border-radius:5px; cursor:pointer;}",
            "button.play {background:#4CAF50; color:white;}",
            "button.view {background:#2196F3; color:white;}",
            "button.open {background:#FF9800; color:white;}",
            "div.item {background:white; padding:10px; border-radius:10px; margin-bottom:20px;}",
            "</style></head><body>",
            f"<h2>{current_dir}</h2>"]
        for sub in subdirs:
            html_lines.append(f"<p><a href='{sub}/index.html'>{sub}</a></p>")
        for video in video_files:
            video_path = os.path.join(current_dir, video)
            frame_files = get_video_screenshots(video_path)
            contact_sheet = make_contact_sheet(frame_files)
            script_name = create_open_script(video_path)
            if contact_sheet:
                img_name = os.path.splitext(video)[0] + "_contact.jpg"
                img_path = os.path.join(current_dir, img_name)
                contact_sheet.save(img_path)
                html_lines.append(f'<div class="item"><p>{video}</p>')
                html_lines.append(f'<img src="{img_name}"><br>')
                html_lines.append(f'<button class="play" onclick="window.location.href=\'{video}\'">播放视频</button>')
                html_lines.append(f'<button class="view" onclick="window.open(\'{img_name}\')">查看大图</button>')
                html_lines.append(f'<button class="open" onclick="window.location.href=\'{script_name}\'">打开目录</button></div>')
        html_lines.append("</body></html>")
        with open(os.path.join(current_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write("\n".join(html_lines))

if __name__ == "__main__":
    input_dir = input("请输入需要处理的目录路径：")
    process_directory(input_dir)

"""
需求说明：
输入一个目录，将该目录及其所有子目录中包含的视频文件处理：
1. 遍历目录及其子目录，找到所有视频文件。
2. 自动检测系统中是否存在 ffmpeg，若不存在则自动下载并配置（Windows 下免配置），下载时显示进度条。
3. 对每个视频，按视频长度平均取 9 个时间点，分别截取一帧画面。
4. 将 9 张截屏拼接成一张大图（3x3）。
5. 在每个最底层目录中，生成一个 HTML 页面：
    - 页面显示该目录下所有视频的拼接图。
    - 每个拼接图下方附有视频文件名。
    - 每个拼接图下面有两个按钮：
        a. 播放视频按钮，点击可播放视频。
        b. 查看大图按钮，点击可查看拼接图大图（支持弹窗放大预览）。
    - 页面使用简洁美观的 CSS 样式，按钮有颜色和圆角，图片自适应居中，并支持点击放大弹窗。
"""

import os
import subprocess
import sys
import urllib.request
import zipfile
from PIL import Image

VIDEO_EXT = ['.mp4', '.avi', '.mkv', '.mov', '.flv']

FFMPEG_URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
FFMPEG_DIR = os.path.join(os.getcwd(), "ffmpeg_bin")

def download_with_progress(url, output_path):
    def reporthook(block_num, block_size, total_size):
        downloaded = block_num * block_size
        percent = downloaded / total_size * 100 if total_size > 0 else 0
        sys.stdout.write(f"\r下载进度: {percent:.2f}%")
        sys.stdout.flush()
    urllib.request.urlretrieve(url, output_path, reporthook)
    print("\n下载完成")

def ensure_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        print("未检测到 ffmpeg，正在下载...")
        zip_path = os.path.join(os.getcwd(), "ffmpeg.zip")
        download_with_progress(FFMPEG_URL, zip_path)
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(FFMPEG_DIR)
        os.remove(zip_path)
        for root, dirs, files in os.walk(FFMPEG_DIR):
            if "ffmpeg.exe" in files:
                bin_path = root
                os.environ["PATH"] = bin_path + os.pathsep + os.environ["PATH"]
                print("ffmpeg 已下载并配置完成")
                return

def get_video_screenshots(video_path, shots=9):
    output_dir = os.path.splitext(video_path)[0] + "_frames"
    os.makedirs(output_dir, exist_ok=True)
    cmd_duration = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", video_path]
    duration = float(subprocess.check_output(cmd_duration).decode().strip())
    timestamps = [(duration / shots) * i for i in range(shots)]
    frame_files = []
    for idx, t in enumerate(timestamps):
        frame_file = os.path.join(output_dir, f"frame_{idx+1}.jpg")
        cmd_capture = ["ffmpeg", "-ss", str(t), "-i", video_path, "-frames:v", "1", "-q:v", "2", frame_file, "-y"]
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
        if not video_files:
            continue
        html_lines = [
            "<html><head><meta charset='utf-8'><style>",
            "body { font-family: Arial, sans-serif; background:#f8f8f8; padding:20px;}",
            "h2 {color:#333;}",
            "img {max-width:100%; height:auto; border-radius:8px; box-shadow:0 2px 6px rgba(0,0,0,0.2); cursor:pointer;}",
            "button {margin:5px; padding:8px 12px; border:none; border-radius:5px; cursor:pointer;}",
            "button:first-of-type {background:#4CAF50; color:white;}",
            "button:last-of-type {background:#2196F3; color:white;}",
            "div {background:white; padding:10px; border-radius:10px; margin-bottom:20px; box-shadow:0 2px 5px rgba(0,0,0,0.1);}",
            "#overlay {position:fixed; display:none; top:0; left:0; width:100%; height:100%; background:rgba(0,0,0,0.8); justify-content:center; align-items:center;}",
            "#overlay img {max-width:90%; max-height:90%; border-radius:10px;}",
            "</style></head><body>",
            f"<h2>{current_dir}</h2>",
            "<div id='overlay' onclick='this.style.display=\"none\"'><img id='overlayImg'></div>"
        ]
        for video in video_files:
            video_path = os.path.join(current_dir, video)
            frame_files = get_video_screenshots(video_path)
            contact_sheet = make_contact_sheet(frame_files)
            if contact_sheet:
                img_name = os.path.splitext(video)[0] + "_contact.jpg"
                img_path = os.path.join(current_dir, img_name)
                contact_sheet.save(img_path)
                html_lines.append(f'<div><p>{video}</p>')
                html_lines.append(f'<img src="{img_name}" onclick="showImage(\'{img_name}\')"><br>')
                html_lines.append(f'<button onclick="window.location.href=\'{video}\'">播放视频</button>')
                html_lines.append(f'<button onclick="showImage(\'{img_name}\')">查看大图</button></div>')
        html_lines.append("<script>function showImage(src){document.getElementById('overlayImg').src=src;document.getElementById('overlay').style.display='flex';}</script>")
        html_lines.append("</body></html>")
        html_path = os.path.join(current_dir, "index.html")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write("\n".join(html_lines))

if __name__ == "__main__":
    input_dir = input("请输入需要处理的目录路径：")
    process_directory(input_dir)

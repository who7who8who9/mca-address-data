# -*- coding: utf-8 -*-
"""
功能需求：
1. 输入一个文件目录，遍历该目录及其子目录，收集所有视频文件。
2. 在该目录下建立三个子目录：low（低清）、medium（中清）、high（高清）。
   - 根据视频分辨率分类（使用短边）：
     低清：短边 < 480
     中清：480 <= 短边 < 720
     高清：短边 >= 720
3. 每个分类目录下，每满 100 个视频文件，创建一个子目录（如 batch_1, batch_2）存放视频。
4. 使用 ffmpeg 从视频生成 9 张截图，并拼接成一张图片（截图时间点平均分布）。
   - 如果系统没有 ffmpeg，则自动下载安装（Windows 下载 zip 并解压，Linux/Mac 使用包管理器安装）。
5. 在每个最底层目录生成一个 HTML 文件，展示该目录下所有视频的拼接图，且每张拼接图下方有对应视频的链接。
6. 单线程顺序处理，保证稳定性。
7. 显示进度条（tqdm）。
"""

import os
import shutil
import subprocess
from pathlib import Path
import uuid
from tqdm import tqdm

# --------------------- 配置 ---------------------
VIDEO_EXTENSIONS = {'.mp4', '.avi', '.mkv', '.mov', '.flv', '.wmv'}
ROOT_DIR = Path(input("请输入要整理的视频目录路径：").strip())
LOW_DIR = ROOT_DIR / "low"
MEDIUM_DIR = ROOT_DIR / "medium"
HIGH_DIR = ROOT_DIR / "high"

# --------------------- 检查/安装 ffmpeg ---------------------
def ensure_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["ffprobe", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("✅ ffmpeg 已安装")
    except FileNotFoundError:
        print("⚠️ 未检测到 ffmpeg，正在安装...")
        if os.name == 'nt':  # Windows
            import zipfile, urllib.request
            url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
            zip_path = ROOT_DIR / "ffmpeg.zip"
            urllib.request.urlretrieve(url, zip_path)
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(ROOT_DIR / "ffmpeg_temp")
            ffmpeg_bin = next((ROOT_DIR / "ffmpeg_temp").rglob("ffmpeg.exe"))
            os.environ["PATH"] += os.pathsep + str(ffmpeg_bin.parent)
            print("✅ ffmpeg 安装完成")
        else:
            subprocess.run(["sudo", "apt", "install", "-y", "ffmpeg"])
            print("✅ ffmpeg 安装完成")

# --------------------- 获取视频分辨率 ---------------------
def get_video_resolution(video_path):
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "csv=s=,:p=0", str(video_path)
    ]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.stdout:
        try:
            w, h = map(int, result.stdout.strip().split(","))
            return w, h
        except:
            return None, None
    return None, None

# --------------------- 生成拼接图 ---------------------
def generate_contact_sheet(video_path, output_image):
    cmd_duration = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(video_path)
    ]
    duration = subprocess.run(cmd_duration, stdout=subprocess.PIPE, text=True)
    try:
        total_sec = float(duration.stdout.strip())
    except:
        total_sec = 0
    if total_sec <= 0:
        return False

    # 每个视频一个唯一临时目录
    temp_dir = Path(output_image).parent / f"tmp_frames_{uuid.uuid4().hex}"
    temp_dir.mkdir(exist_ok=True)

    intervals = [total_sec * i / 10 for i in range(1, 10)]
    for idx, sec in enumerate(intervals, start=1):
        img_file = temp_dir / f"frame_{idx}.jpg"
        subprocess.run([
            "ffmpeg", "-y", "-ss", str(sec), "-i", str(video_path),
            "-frames:v", "1", "-q:v", "2", str(img_file)
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    subprocess.run([
        "ffmpeg", "-y", "-i", f"{temp_dir}/frame_%d.jpg",
        "-filter_complex", "tile=3x3", str(output_image)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    shutil.rmtree(temp_dir, ignore_errors=True)
    return True

# --------------------- 分类移动视频（按短边分辨率） ---------------------
def move_video_to_category(video_path, width, height):
    if width is None or height is None:
        target_base = LOW_DIR
    else:
        short_edge = min(width, height)
        if short_edge < 480:
            target_base = LOW_DIR
        elif short_edge < 720:
            target_base = MEDIUM_DIR
        else:
            target_base = HIGH_DIR

    target_base.mkdir(exist_ok=True)
    all_files = list(target_base.rglob("*.*"))
    video_count = sum(1 for f in all_files if f.suffix.lower() in VIDEO_EXTENSIONS)
    batch_num = video_count // 100
    target_dir = target_base / f"batch_{batch_num+1}"
    target_dir.mkdir(parents=True, exist_ok=True)

    target_file = target_dir / video_path.name
    shutil.copy2(video_path, target_file)
    return target_file

# --------------------- 生成 HTML ---------------------
def generate_html(directory):
    html_path = directory / "index.html"
    videos = [f for f in directory.iterdir() if f.suffix.lower() in VIDEO_EXTENSIONS]
    with open(html_path, "w", encoding="utf-8") as f:
        f.write("<html><head><meta charset='utf-8'><title>视频目录</title></head><body>\n")
        for v in videos:
            img_path = v.with_suffix(".jpg").name
            if Path(directory / img_path).exists():
                f.write(f"<div><img src='{img_path}' style='width:600px;'><br>")
                f.write(f"<a href='{v.name}'>{v.name}</a></div><hr>\n")
        f.write("</body></html>")

# --------------------- 主逻辑 ---------------------
def main():
    ensure_ffmpeg()

    # 收集所有视频文件
    all_videos = [Path(root) / file
                  for root, dirs, files in os.walk(ROOT_DIR)
                  for file in files
                  if Path(file).suffix.lower() in VIDEO_EXTENSIONS
                  and ROOT_DIR not in Path(root).parents]

    print(f"共找到 {len(all_videos)} 个视频文件，开始处理...\n")

    for video_path in tqdm(all_videos, desc="处理进度", unit="视频"):
        try:
            w, h = get_video_resolution(video_path)
            new_path = move_video_to_category(video_path, w, h)
            contact_img = new_path.with_suffix(".jpg")
            generate_contact_sheet(new_path, contact_img)
        except Exception as e:
            print(f"\n❌ 处理失败: {video_path} - {e}")

    # 生成 HTML
    for category_dir in [LOW_DIR, MEDIUM_DIR, HIGH_DIR]:
        if category_dir.exists():
            for subdir in category_dir.iterdir():
                if subdir.is_dir():
                    generate_html(subdir)

    print("\n✅ 所有处理完成！")

if __name__ == "__main__":
    main()

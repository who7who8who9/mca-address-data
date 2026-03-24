import os
import json
import cv2
import threading
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
from PIL import Image, ImageTk

DB_FILE = "video_tags.json"
VIDEO_EXTENSIONS = {".mp4", ".avi", ".mkv", ".mov", ".flv"}

# 数据库加载
if os.path.exists(DB_FILE):
    with open(DB_FILE, "r", encoding="utf-8") as f:
        video_tags = json.load(f)
else:
    video_tags = {}

current_video_path = None
cap = None
playing = False
paused = False
total_frames = 0
current_frame = 0

def save_db():
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(video_tags, f, ensure_ascii=False, indent=2)

def scan_videos_in_folder():
    folder = filedialog.askdirectory()
    if not folder:
        return
    count = 0
    for root_dir, _, files in os.walk(folder):
        for file in files:
            ext = os.path.splitext(file)[1].lower()
            if ext in VIDEO_EXTENSIONS:
                full_path = os.path.join(root_dir, file)
                if full_path not in video_tags:
                    video_tags[full_path] = []
                    count += 1
    save_db()
    messagebox.showinfo("扫描完成", f"共添加 {count} 个新视频")
    refresh_video_list()

def refresh_video_list():
    video_list.delete(0, tk.END)
    for path in video_tags.keys():
        video_list.insert(tk.END, path)

def play_video(path):
    global cap, playing, paused, total_frames, current_video_path, current_frame
    if cap:
        cap.release()
    cap = cv2.VideoCapture(path)
    current_video_path = path
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    current_frame = 0
    progress_slider.config(to=total_frames - 1)
    playing = True
    paused = False
    threading.Thread(target=update_video_frame).start()

def update_video_frame():
    global cap, playing, paused, current_frame
    while playing and cap and cap.isOpened():
        if not paused:
            ret, frame = cap.read()
            if not ret:
                break
            current_frame = int(cap.get(cv2.CAP_PROP_POS_FRAMES))
            progress_slider.set(current_frame)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame).resize((400, 300))
            imgtk = ImageTk.PhotoImage(image=img)
            video_panel.imgtk = imgtk
            video_panel.config(image=imgtk)
        cv2.waitKey(30)

def stop_video():
    global playing
    playing = False

def toggle_pause():
    global paused
    paused = not paused

def seek_video(frame_number):
    global cap, current_frame
    if cap:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(frame_number))
        current_frame = int(frame_number)

def add_tags():
    global current_video_path
    if not current_video_path:
        messagebox.showwarning("警告", "请先播放一个视频")
        return
    tags = simpledialog.askstring("添加标签", "输入标签（用逗号分隔）:")
    if tags:
        tag_list = [t.strip() for t in tags.split(",")]
        video_tags[current_video_path] = list(set(video_tags[current_video_path] + tag_list))
        save_db()
        messagebox.showinfo("成功", f"已为视频添加标签: {', '.join(tag_list)}")

def search_video():
    tag = simpledialog.askstring("搜索", "输入要搜索的标签:")
    if not tag:
        return
    results = [v for v, t in video_tags.items() if tag in t]
    if results:
        video_list.delete(0, tk.END)
        for path in results:
            video_list.insert(tk.END, path)
    else:
        messagebox.showinfo("结果", "未找到匹配的视频")

# Tkinter UI
root = tk.Tk()
root.title("视频标签管理器（带进度条）")

frame_left = tk.Frame(root)
frame_left.pack(side=tk.LEFT, padx=10, pady=10)

frame_right = tk.Frame(root)
frame_right.pack(side=tk.RIGHT, padx=10, pady=10)

video_list = tk.Listbox(frame_left, width=60, height=20)
video_list.pack()

btn_scan = tk.Button(frame_left, text="扫描文件夹", command=scan_videos_in_folder, width=20)
btn_scan.pack(pady=5)

btn_search = tk.Button(frame_left, text="搜索视频", command=search_video, width=20)
btn_search.pack(pady=5)

video_panel = tk.Label(frame_right)
video_panel.pack()

progress_slider = tk.Scale(frame_right, from_=0, to=100, orient=tk.HORIZONTAL, length=400, command=seek_video)
progress_slider.pack()

btn_play = tk.Button(frame_right, text="播放视频", command=lambda: play_video(video_list.get(tk.ACTIVE)), width=20)
btn_play.pack(pady=5)

btn_pause = tk.Button(frame_right, text="播放/暂停", command=toggle_pause, width=20)
btn_pause.pack(pady=5)

btn_stop = tk.Button(frame_right, text="停止播放", command=stop_video, width=20)
btn_stop.pack(pady=5)

btn_add_tag = tk.Button(frame_right, text="添加标签", command=add_tags, width=20)
btn_add_tag.pack(pady=5)

refresh_video_list()
root.mainloop()

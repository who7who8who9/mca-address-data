'''
需求说明：
1. 程序启动后，左侧为视频预览窗口（控制大小，方便屏幕查看）。
2. 用户可选择一个目录，程序会扫描该目录下的所有视频文件，并在右侧列出可选择的视频列表。
3. 可以在窗口中依次预览这些视频，并在预览时显示该视频的时长（时:分:秒）和分辨率。
4. 支持快进功能：可以在预览时通过按钮快进到视频后面。
5. 界面右侧有两个按钮：
   - 按钮1：将当前视频复制到目标目录 A（用户可选择）。
   - 按钮2：将当前视频复制到目标目录 B（用户可选择）。
6. 每操作一个视频后，自动切换到下一个视频继续预览。
7. 支持的常见视频格式：mp4、avi、mkv。
'''

import os
import cv2
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

class VideoSorterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("视频分类工具")
        
        # 默认目标目录
        self.target_a = None
        self.target_b = None
        
        # 视频显示区域
        self.video_label = tk.Label(root)
        self.video_label.pack(side="left", padx=10, pady=10)
        
        # 视频信息区域
        self.info_label = tk.Label(root, text="视频信息将在此显示", justify="left")
        self.info_label.pack(side="bottom", fill="x", padx=10, pady=5)
        
        # 右侧功能区
        right_frame = tk.Frame(root)
        right_frame.pack(side="right", fill="y", padx=10, pady=10)
        
        # 选择目录按钮
        tk.Button(right_frame, text="选择视频目录", command=self.load_directory).pack(pady=5)
        
        # 设置目标目录按钮
        tk.Button(right_frame, text="设置目录A", command=self.set_target_a).pack(pady=5)
        tk.Button(right_frame, text="设置目录B", command=self.set_target_b).pack(pady=5)
        
        # 视频列表
        self.video_listbox = tk.Listbox(right_frame, height=20, width=40)
        self.video_listbox.pack(pady=5)
        self.video_listbox.bind("<<ListboxSelect>>", self.on_select_video)
        
        # 操作按钮
        tk.Button(right_frame, text="复制到A", command=lambda: self.copy_video(self.target_a)).pack(pady=5)
        tk.Button(right_frame, text="复制到B", command=lambda: self.copy_video(self.target_b)).pack(pady=5)
        
        # 快进按钮
        tk.Button(right_frame, text="快进10秒", command=self.fast_forward).pack(pady=5)
        
        self.video_files = []
        self.current_index = 0
        self.cap = None
        self.playing = False
        self.fps = 0

    def load_directory(self):
        folder = filedialog.askdirectory()
        if not folder:
            return
        self.video_files = [os.path.join(folder, f) for f in os.listdir(folder)
                            if f.lower().endswith((".mp4", ".avi", ".mkv"))]
        self.video_files.sort()
        self.current_index = 0
        self.video_listbox.delete(0, tk.END)
        for f in self.video_files:
            self.video_listbox.insert(tk.END, os.path.basename(f))
        if not self.video_files:
            messagebox.showinfo("提示", "目录下没有视频文件！")
            return
        self.play_video()

    def set_target_a(self):
        folder = filedialog.askdirectory()
        if folder:
            self.target_a = folder
            messagebox.showinfo("提示", f"目录A已设置为: {folder}")

    def set_target_b(self):
        folder = filedialog.askdirectory()
        if folder:
            self.target_b = folder
            messagebox.showinfo("提示", f"目录B已设置为: {folder}")

    def play_video(self):
        if self.cap:
            self.cap.release()
        if self.current_index >= len(self.video_files):
            messagebox.showinfo("提示", "所有视频已处理完成！")
            return
        video_path = self.video_files[self.current_index]
        self.cap = cv2.VideoCapture(video_path)

        # 获取视频信息
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / self.fps if self.fps > 0 else 0
        hours = int(duration // 3600)
        minutes = int((duration % 3600) // 60)
        seconds = int(duration % 60)
        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        info_text = f"文件: {os.path.basename(video_path)}\n时长: {hours:02d}:{minutes:02d}:{seconds:02d}\n分辨率: {width}x{height}"
        self.info_label.config(text=info_text)

        # 高亮列表中的当前视频
        self.video_listbox.selection_clear(0, tk.END)
        self.video_listbox.selection_set(self.current_index)
        self.video_listbox.activate(self.current_index)

        self.playing = True
        self.update_frame()

    def update_frame(self):
        if not self.playing:
            return
        ret, frame = self.cap.read()
        if ret:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            # 调整显示大小
            frame = cv2.resize(frame, (480, 320))
            img = Image.fromarray(frame)
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk
            self.video_label.config(image=imgtk)
            self.root.after(30, self.update_frame)
        else:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # 循环播放
            self.update_frame()

    def fast_forward(self):
        if not self.cap or not self.fps:
            return
        current_frame = int(self.cap.get(cv2.CAP_PROP_POS_FRAMES))
        skip_frames = int(self.fps * 10)  # 快进10秒
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, current_frame + skip_frames)

    def on_select_video(self, event):
        if not self.video_files:
            return
        selection = self.video_listbox.curselection()
        if selection:
            self.current_index = selection[0]
            self.play_video()

    def copy_video(self, target_dir):
        if not self.video_files:
            return
        if not target_dir:
            messagebox.showwarning("提示", "请先设置目标目录！")
            return
        video_path = self.video_files[self.current_index]
        os.makedirs(target_dir, exist_ok=True)
        shutil.copy(video_path, os.path.join(target_dir, os.path.basename(video_path)))
        self.next_video()

    def next_video(self):
        self.current_index += 1
        if self.current_index < len(self.video_files):
            self.play_video()
        else:
            messagebox.showinfo("提示", "所有视频已处理完成！")

if __name__ == "__main__":
    root = tk.Tk()
    app = VideoSorterApp(root)
    root.mainloop()

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import urllib.request
import urllib.parse
import json
import threading
import os
import pickle
from datetime import datetime, timedelta

class LyricDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("音乐歌词下载工具")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # 添加版权声明标签
        self.create_copyright_label()
        
        # 创建平台选择标签
        self.platform_var = tk.StringVar(value="netease")
        self.create_platform_selector()
        
        # 创建搜索框
        self.create_search_box()
        
        # 创建搜索结果列表
        self.create_results_list()
        
        # 创建歌词预览框
        self.create_lyric_preview()
        
        # 创建操作按钮
        self.create_action_buttons()
        
        # 创建状态栏
        self.create_status_bar()
        
        # 设置样式
        self.style = ttk.Style()
        self.style.configure("TButton", padding=6)
        self.style.configure("TEntry", padding=6)
        self.style.configure("Treeview", rowheight=25)
        
        # 显示启动弹窗
        self.show_startup_dialog()
    
    def create_copyright_label(self):
        """在界面右侧顶部添加版权声明标签"""
        copyright_frame = tk.Frame(self.root)
        copyright_frame.pack(side="top", fill="x", padx=10, pady=5)
        
        # 在右侧添加版权标签
        copyright_label = tk.Label(
            copyright_frame, 
            text="哔哩哔哩〈一枕黄粱浮生尽〉开发  未经授权，禁止商用",
            font=("微软雅黑", 10),
            fg="#666666",
            anchor="e"
        )
        copyright_label.pack(side="right", fill="x", expand=True)
    
    def show_startup_dialog(self):
        """显示启动弹窗"""
        # 检查是否需要显示弹窗
        if self.should_show_reminder():
            # 创建弹窗
            dialog = tk.Toplevel(self.root)
            dialog.title("提示")
            dialog.geometry("400x200")
            dialog.transient(self.root)
            dialog.grab_set()
            
            # 居中弹窗
            dialog.update_idletasks()
            width = dialog.winfo_width()
            height = dialog.winfo_height()
            x = (self.root.winfo_screenwidth() // 2) - (width // 2)
            y = (self.root.winfo_screenheight() // 2) - (height // 2)
            dialog.geometry(f"+{x}+{y}")
            
            # 添加内容
            tk.Label(dialog, text="哔哩哔哩一枕黄粱浮生尽开发", 
                    font=("微软雅黑", 12, "bold")).pack(pady=10)
            
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            tk.Label(dialog, text=f"当前系统时间: {current_time}").pack(pady=5)
            
            # 添加复选框
            self.no_reminder_var = tk.BooleanVar(value=False)
            ttk.Checkbutton(dialog, text="今日内不再提醒", 
                           variable=self.no_reminder_var).pack(pady=10)
            
            # 添加确定按钮
            ttk.Button(dialog, text="确定", 
                      command=lambda: self.close_dialog(dialog)).pack(pady=10)
    
    def should_show_reminder(self):
        """检查是否需要显示提醒"""
        try:
            # 尝试加载设置
            if os.path.exists("reminder_settings.pkl"):
                with open("reminder_settings.pkl", "rb") as f:
                    settings = pickle.load(f)
                
                # 检查是否在同一天
                last_date = settings.get("last_date")
                no_reminder = settings.get("no_reminder", False)
                
                if no_reminder and last_date == datetime.now().date():
                    return False
        except:
            pass
        return True
    
    def close_dialog(self, dialog):
        """关闭弹窗并保存设置"""
        if self.no_reminder_var.get():
            # 保存设置
            settings = {
                "last_date": datetime.now().date(),
                "no_reminder": True
            }
            with open("reminder_settings.pkl", "wb") as f:
                pickle.dump(settings, f)
        
        dialog.destroy()
    
    def create_platform_selector(self):
        frame = ttk.LabelFrame(self.root, text="选择音乐平台")
        frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Radiobutton(frame, text="网易云音乐", variable=self.platform_var, 
                        value="netease").pack(side="left", padx=5, pady=5)
        ttk.Radiobutton(frame, text="酷狗音乐", variable=self.platform_var, 
                        value="kugou").pack(side="left", padx=5, pady=5)
    
    def create_search_box(self):
        frame = ttk.Frame(self.root)
        frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(frame, text="搜索歌曲:").pack(side="left", padx=5)
        
        self.search_entry = ttk.Entry(frame, width=40)
        self.search_entry.pack(side="left", padx=5, fill="x", expand=True)
        self.search_entry.bind("<Return>", lambda e: self.search_songs())
        
        self.search_button = ttk.Button(frame, text="搜索", command=self.search_songs)
        self.search_button.pack(side="left", padx=5)
    
    def create_results_list(self):
        frame = ttk.LabelFrame(self.root, text="搜索结果")
        frame.pack(fill="both", padx=10, pady=5, expand=True)
        
        # 创建树状视图
        columns = ("歌曲", "歌手", "专辑")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse")
        
        # 设置列标题
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor="w")
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # 绑定选择事件
        self.tree.bind("<<TreeviewSelect>>", self.on_song_selected)
    
    def create_lyric_preview(self):
        frame = ttk.LabelFrame(self.root, text="歌词预览")
        frame.pack(fill="both", padx=10, pady=5, expand=True)
        
        self.lyric_text = scrolledtext.ScrolledText(frame, wrap="word", height=10)
        self.lyric_text.pack(fill="both", expand=True, padx=5, pady=5)
        self.lyric_text.config(state="disabled")
    
    def create_action_buttons(self):
        frame = ttk.Frame(self.root)
        frame.pack(fill="x", padx=10, pady=5)
        
        self.save_button = ttk.Button(frame, text="保存为TXT", command=self.save_lyrics)
        self.save_button.pack(side="right", padx=5)
        
        self.clear_button = ttk.Button(frame, text="清空", command=self.clear_all)
        self.clear_button.pack(side="right", padx=5)
    
    def create_status_bar(self):
        self.status_var = tk.StringVar()
        self.status_var.set("就绪")
        
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w")
        status_bar.pack(side="bottom", fill="x")
    
    def search_songs(self):
        query = self.search_entry.get().strip()
        if not query:
            messagebox.showwarning("输入错误", "请输入歌曲名称")
            return
        
        platform = self.platform_var.get()
        self.status_var.set(f"正在搜索: {query}...")
        self.search_button.config(state="disabled")
        
        # 在新线程中执行搜索
        threading.Thread(target=self._search_songs, args=(query, platform), daemon=True).start()
    
    def _search_songs(self, query, platform):
        try:
            if platform == "netease":
                songs = self.search_netease_music(query)
            else:
                songs = self.search_kugou_music(query)
            
            # 更新UI
            self.root.after(0, self.update_results_list, songs)
            self.status_var.set(f"找到 {len(songs)} 首歌曲")
        except Exception as e:
            self.root.after(0, messagebox.showerror, "搜索错误", f"搜索失败: {str(e)}")
            self.root.after(0, lambda: self.status_var.set("搜索失败"))
        finally:
            self.root.after(0, lambda: self.search_button.config(state="normal"))
    
    def search_netease_music(self, query):
        # 构建搜索URL
        search_url = f"http://music.163.com/api/search/get/web?csrf_token=hlpretag=&hlposttag=&s={urllib.parse.quote(query)}&type=1&offset=0&total=true&limit=20"
        
        # 发送请求
        req = urllib.request.Request(
            search_url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                "Referer": "http://music.163.com/"
            }
        )
        
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode("utf-8"))
        
        # 解析搜索结果
        songs = []
        for song in data["result"]["songs"]:
            songs.append({
                "name": song["name"],
                "artist": ", ".join(artist["name"] for artist in song["artists"]),
                "album": song["album"]["name"],
                "id": song["id"]
            })
        
        return songs
    
    def search_kugou_music(self, query):
        # 构建搜索URL
        search_url = f"http://mobilecdn.kugou.com/api/v3/search/song?format=json&keyword={urllib.parse.quote(query)}&page=1&pagesize=20"
        
        # 发送请求
        req = urllib.request.Request(
            search_url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
        )
        
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode("utf-8"))
        
        # 解析搜索结果
        songs = []
        for song in data["data"]["info"]:
            songs.append({
                "name": song["songname"],
                "artist": song["singername"],
                "album": song["album_name"],
                "id": song["hash"]
            })
        
        return songs
    
    def update_results_list(self, songs):
        # 清空现有结果
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # 添加新结果
        for song in songs:
            self.tree.insert("", "end", values=(
                song["name"],
                song["artist"],
                song["album"]
            ), tags=(song["id"],))
    
    def on_song_selected(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        
        # 获取选中的歌曲ID
        song_id = self.tree.item(selected[0], "tags")[0]
        platform = self.platform_var.get()
        
        self.status_var.set("正在获取歌词...")
        self.save_button.config(state="disabled")
        
        # 在新线程中获取歌词
        threading.Thread(target=self._get_lyrics, args=(song_id, platform), daemon=True).start()
    
    def _get_lyrics(self, song_id, platform):
        try:
            if platform == "netease":
                lyrics = self.get_netease_lyrics(song_id)
            else:
                lyrics = self.get_kugou_lyrics(song_id)
            
            # 更新UI
            self.root.after(0, self.update_lyric_preview, lyrics)
            self.root.after(0, lambda: self.status_var.set("歌词获取成功"))
        except Exception as e:
            self.root.after(0, messagebox.showerror, "获取歌词错误", f"获取歌词失败: {str(e)}")
            self.root.after(0, lambda: self.status_var.set("获取歌词失败"))
        finally:
            self.root.after(0, lambda: self.save_button.config(state="normal"))
    
    def get_netease_lyrics(self, song_id):
        # 构建歌词URL
        lyric_url = f"http://music.163.com/api/song/lyric?id={song_id}&lv=1"
        
        # 发送请求
        req = urllib.request.Request(
            lyric_url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                "Referer": "http://music.163.com/"
            }
        )
        
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode("utf-8"))
        
        # 解析歌词
        return data["lrc"]["lyric"]
    
    def get_kugou_lyrics(self, song_hash):
        # 第一步：获取歌词ID
        key_url = f"http://krcs.kugou.com/search?ver=1&man=yes&client=mobi&keyword=&duration=&hash={song_hash}"
        
        req = urllib.request.Request(
            key_url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
        )
        
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode("utf-8"))
        
        if not data["candidates"]:
            raise Exception("未找到歌词")
        
        lyric_id = data["candidates"][0]["id"]
        access_key = data["candidates"][0]["accesskey"]
        
        # 第二步：下载歌词
        lyric_url = f"http://lyrics.kugou.com/download?ver=1&client=pc&id={lyric_id}&accesskey={access_key}&fmt=lrc&charset=utf8"
        
        req = urllib.request.Request(
            lyric_url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
        )
        
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode("utf-8"))
        
        # 解码Base64编码的歌词
        import base64
        lyric_content = base64.b64decode(data["content"]).decode("utf-8")
        
        return lyric_content
    
    def update_lyric_preview(self, lyrics):
        self.lyric_text.config(state="normal")
        self.lyric_text.delete(1.0, "end")
        self.lyric_text.insert("end", lyrics)
        self.lyric_text.config(state="disabled")
    
    def save_lyrics(self):
        # 获取歌词内容
        self.lyric_text.config(state="normal")
        lyrics = self.lyric_text.get(1.0, "end-1c")
        self.lyric_text.config(state="disabled")
        
        if not lyrics.strip():
            messagebox.showwarning("保存错误", "没有歌词内容可保存")
            return
        
        # 打开文件保存对话框
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")],
            title="保存歌词文件"
        )
        
        if not file_path:
            return
        
        try:
            # 保存为UTF-8编码
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(lyrics)
            
            self.status_var.set(f"歌词已保存至: {os.path.basename(file_path)}")
            messagebox.showinfo("保存成功", "歌词已成功保存")
        except Exception as e:
            messagebox.showerror("保存错误", f"保存文件失败: {str(e)}")
            self.status_var.set("保存失败")
    
    def clear_all(self):
        # 清空搜索结果
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # 清空歌词预览
        self.lyric_text.config(state="normal")
        self.lyric_text.delete(1.0, "end")
        self.lyric_text.config(state="disabled")
        
        # 清空搜索框
        self.search_entry.delete(0, "end")
        
        self.status_var.set("已清空所有内容")

if __name__ == "__main__":
    root = tk.Tk()
    app = LyricDownloader(root)
    root.mainloop()



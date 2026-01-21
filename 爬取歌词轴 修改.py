import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import urllib.request
import urllib.parse
import json
import threading
import re

class LyricsExtractorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("网易云音乐歌词轴提取工具")
        self.root.geometry("600x500")
        self.root.resizable(True, True)
        
        self.create_widgets()
        
    def create_widgets(self):
        # 输入框区域
        input_frame = ttk.LabelFrame(self.root, text="音乐链接")
        input_frame.pack(fill="x", padx=10, pady=10)
        
        ttk.Label(input_frame, text="网易云音乐链接:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.url_entry = ttk.Entry(input_frame, width=50)
        self.url_entry.grid(row=0, column=1, padx=5, pady=5, sticky="we")
        self.url_entry.insert(0, "https://music.163.com/#/song?id=")
        
        # 按钮区域
        button_frame = ttk.Frame(self.root)
        button_frame.pack(fill="x", padx=10, pady=5)
        
        self.fetch_button = ttk.Button(button_frame, text="获取歌词轴", command=self.start_fetch_thread)
        self.fetch_button.pack(side="left", padx=5)
        
        self.save_button = ttk.Button(button_frame, text="保存为TXT", command=self.save_to_txt, state="disabled")
        self.save_button.pack(side="left", padx=5)
        
        # 状态区域
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w")
        status_bar.pack(side="bottom", fill="x", padx=10, pady=5)
        
        # 结果展示区域
        result_frame = ttk.LabelFrame(self.root, text="歌词轴预览")
        result_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.result_text = tk.Text(result_frame, wrap="word", height=15)
        self.result_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        scrollbar = ttk.Scrollbar(result_frame, command=self.result_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.result_text.config(yscrollcommand=scrollbar.set)
        
        # 存储歌词数据
        self.lyrics_data = None
    
    def start_fetch_thread(self):
        """启动线程获取歌词"""
        self.status_var.set("正在获取歌词...")
        self.fetch_button.config(state="disabled")
        self.save_button.config(state="disabled")
        
        url = self.url_entry.get()
        thread = threading.Thread(target=self.fetch_lyrics, args=(url,))
        thread.daemon = True
        thread.start()
    
    def fetch_lyrics(self, url):
        """获取歌词数据"""
        try:
            # 从URL提取歌曲ID（哔哩哔哩一枕黄粱浮生尽编写）
            song_id = self.extract_song_id(url)
            if not song_id:
                self.show_error("无效的网易云音乐链接")
                return
            
            # 构建API请求URL
            api_url = f"https://music.163.com/api/song/lyric?id={song_id}&lv=-1"
            
            # 发送HTTP请求
            req = urllib.request.Request(
                api_url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                    "Referer": "https://music.163.com/"
                }
            )
            
            with urllib.request.urlopen(req) as response:
                data = response.read().decode("utf-8")
                json_data = json.loads(data)
                
                # 提取歌词信息
                if "lrc" in json_data and "lyric" in json_data["lrc"]:
                    self.lyrics_data = json_data["lrc"]["lyric"]
                    self.display_lyrics()
                    self.status_var.set("歌词获取成功")
                    self.save_button.config(state="normal")
                else:
                    self.show_error("未找到歌词信息")
        
        except Exception as e:
            self.show_error(f"获取歌词失败: {str(e)}")
        finally:
            self.fetch_button.config(state="normal")
    
    def extract_song_id(self, url):
        """从URL中提取歌曲ID"""
        # 尝试从URL参数中提取ID
        parsed = urllib.parse.urlparse(url)
        query = urllib.parse.parse_qs(parsed.query)
        
        if "id" in query:
            return query["id"][0]
        
        # 尝试从路径中提取ID
        match = re.search(r"/song\?id=(\d+)", url)
        if match:
            return match.group(1)
        
        # 尝试直接匹配数字ID
        match = re.search(r"\d+", url)
        if match:
            return match.group(0)
        
        return None
    
    def display_lyrics(self):
        """在文本框中显示歌词"""
        self.result_text.config(state="normal")
        self.result_text.delete(1.0, tk.END)
        
        if self.lyrics_data:
            # 解析歌词时间轴
            lines = self.lyrics_data.split("\n")
            for line in lines:
                # 移除时间标签
                clean_line = re.sub(r"\[.*?\]", "", line).strip()
                if clean_line:
                    self.result_text.insert(tk.END, clean_line + "\n")
        
        self.result_text.config(state="disabled")
    
    def save_to_txt(self):
        """将歌词保存为TXT文件"""
        if not self.lyrics_data:
            self.show_error("没有可保存的歌词数据")
            return
        
        # 让用户选择保存位置（哔哩哔哩一枕黄粱浮生尽编写）
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")],
            title="保存歌词文件"
        )
        
        if not file_path:  # 用户取消了保存（哔哩哔哩一枕黄粱浮生尽编写）
            return
        
        try:
            # 保存为UTF-8编码的文本文件（哔哩哔哩一枕黄粱浮生尽编写）
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(self.lyrics_data)
            self.status_var.set(f"歌词已保存至: {file_path}")
        except Exception as e:
            self.show_error(f"保存文件失败: {str(e)}")
    
    def show_error(self, message):
        """显示错误消息"""
        self.status_var.set(message)
        messagebox.showerror("错误", message)
        self.fetch_button.config(state="normal")
        self.save_button.config(state="disabled")

if __name__ == "__main__":
    root = tk.Tk()
    app = LyricsExtractorApp(root)
    root.mainloop()

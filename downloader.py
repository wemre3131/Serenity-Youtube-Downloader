import customtkinter as ctk
import yt_dlp
import threading
import pyperclip
import requests
import os
import re
from PIL import Image
from io import BytesIO

# --- Configuration & Theme ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class SerenityDownloader(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Serenity YouTube Video Downloader")
        self.geometry("850x750")

        # 1. Setup Download Folder (Desktop/Serenity)
        self.download_path = os.path.join(os.path.expanduser("~"), "Desktop", "Serenity")
        if not os.path.exists(self.download_path):
            os.makedirs(self.download_path)

        # --- UI LAYOUT ---
        self.label = ctk.CTkLabel(self, text="SERENITY", font=ctk.CTkFont(size=32, weight="bold"))
        self.label.pack(pady=(20, 10))

        # URL Input Area
        self.entry_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.entry_frame.pack(fill="x", padx=60, pady=10)
        
        self.url_entry = ctk.CTkEntry(self.entry_frame, placeholder_text="Paste YouTube URL here...", height=45)
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.paste_btn = ctk.CTkButton(self.entry_frame, text="Paste", width=90, height=45, command=self.paste_and_fetch)
        self.paste_btn.pack(side="right")

        # Preview Card Area
        self.preview_frame = ctk.CTkFrame(self, width=480, height=270, corner_radius=15, border_width=1)
        self.preview_frame.pack(pady=10)
        self.preview_frame.pack_propagate(False)
        self.thumbnail_label = ctk.CTkLabel(self.preview_frame, text="Preview will appear here")
        self.thumbnail_label.pack(expand=True)

        self.title_label = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=14), wraplength=600)
        self.title_label.pack(pady=5)

        # Quality Selector
        self.quality_var = ctk.StringVar(value="Best (Up to 4K)")
        self.quality_menu = ctk.CTkOptionMenu(self, values=["Best (Up to 4K)", "1080p", "720p", "Audio Only (MP3)"], 
                                             variable=self.quality_var, width=250)
        self.quality_menu.pack(pady=10)

        # Action Button
        self.dl_btn = ctk.CTkButton(self, text="START DOWNLOAD", command=self.start_download_thread, 
                                   fg_color="#2ecc71", hover_color="#27ae60", font=ctk.CTkFont(weight="bold"), 
                                   height=50, width=250)
        self.dl_btn.pack(pady=15)

        # Progress & Status Indicators
        self.status_label = ctk.CTkLabel(self, text="Status: Idle", text_color="gray")
        self.status_label.pack()
        
        self.eta_label = ctk.CTkLabel(self, text="ETA: --:--", font=ctk.CTkFont(size=12))
        self.eta_label.pack()

        self.progress_bar = ctk.CTkProgressBar(self, width=500)
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=10)

    # --- CORE LOGIC ---

    def paste_and_fetch(self):
        url = pyperclip.paste()
        self.url_entry.delete(0, 'end')
        self.url_entry.insert(0, url)
        # Fetch metadata in a background thread so UI doesn't hang
        threading.Thread(target=self.fetch_metadata, args=(url,), daemon=True).start()

    def fetch_metadata(self, url):
        self.status_label.configure(text="Status: Fetching info...", text_color="white")
        try:
            with yt_dlp.YoutubeDL({'quiet': True, 'nocolors': True}) as ydl:
                info = ydl.extract_info(url, download=False)
                self.title_label.configure(text=info.get('title', 'Unknown Title'))
                
                # Fetch Thumbnail image
                response = requests.get(info.get('thumbnail'))
                img_data = Image.open(BytesIO(response.content)).resize((480, 270))
                ctk_img = ctk.CTkImage(light_image=img_data, dark_image=img_data, size=(480, 270))
                
                self.thumbnail_label.configure(image=ctk_img, text="")
                self.status_label.configure(text="Status: Ready", text_color="#2ecc71")
        except:
            self.status_label.configure(text="Status: Metadata Error", text_color="red")

    def progress_hook(self, d):
        if d['status'] == 'downloading':
            # 1. Get raw percentage string
            p_raw = d.get('_percent_str', '0%')
            # 2. Strip ANSI colors and special characters using Regex to prevent float errors
            p_clean = re.sub(r'\x1b\[[0-9;]*m', '', p_raw).replace('%', '').strip()
            
            try:
                progress_val = float(p_clean) / 100
                self.progress_bar.set(progress_val)
                
                speed = d.get('_speed_str', 'N/A')
                eta = d.get('_eta_str', 'N/A')
                
                self.status_label.configure(text=f"Downloading: {p_clean}% at {speed}", text_color="white")
                self.eta_label.configure(text=f"Estimated time remaining: {eta}")
            except:
                pass
        
        if d['status'] == 'finished':
            self.status_label.configure(text="Status: Finalizing file...", text_color="yellow")

    def download_video(self):
        url = self.url_entry.get()
        if not url:
            self.status_label.configure(text="Error: No URL provided", text_color="red")
            return

        choice = self.quality_var.get()
        output_template = os.path.join(self.download_path, '%(title)s.%(ext)s')

        # yt-dlp Configuration
        ydl_opts = {
            'progress_hooks': [self.progress_hook],
            'outtmpl': output_template,
            'nocolors': True,
            'noplaylist': True,
            'merge_output_format': 'mp4', # Ensures the final container is MP4
        }

        # Format Selection Logic (Forcing MP4)
        if choice == "Audio Only (MP3)":
            ydl_opts.update({
                'format': 'bestaudio/best', 
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }]
            })
        elif choice == "1080p":
            ydl_opts['format'] = 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
        elif choice == "720p":
            ydl_opts['format'] = 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
        else:
            # Best Quality (Up to 4K) forced to MP4
            ydl_opts['format'] = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            self.status_label.configure(text="Status: Complete! Saved to Desktop/Serenity", text_color="#2ecc71")
            self.progress_bar.set(1)
            self.eta_label.configure(text="ETA: 00:00")
        except Exception as e:
            self.status_label.configure(text=f"Status: Download Failed", text_color="red")

    def start_download_thread(self):
        self.progress_bar.set(0)
        # Start download in daemon thread so closing the app stops the download
        threading.Thread(target=self.download_video, daemon=True).start()

if __name__ == "__main__":
    app = SerenityDownloader()
    app.mainloop()

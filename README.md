# Serenity YouTube Video Downloader

Serenity is a sleek, dark-themed GUI application built in Python for downloading YouTube videos with ease. It features a modern interface, real-time progress tracking, and high-quality MP4 output.

## ✨ Features
- **Sleek Dark UI**: Built with CustomTkinter for a modern macOS/Windows 11 aesthetic.
- **Smart Paste**: Automatically fetches video metadata (title and thumbnail) on paste.
- **High Quality**: Supports 4K, 1080p, and 720p downloads.
- **Forced MP4**: Automatically handles format conversion to ensure files are saved as `.mp4`.
- **Live Stats**: Displays download speed, percentage, and Estimated Time Remaining (ETA).
- **Auto-Organize**: Saves all downloads to a `Serenity` folder on your Desktop.

## 🚀 Getting Started

### Prerequisites
1. **Python 3.7+**
2. **FFmpeg**: This is **required** to merge high-quality video and audio. 
   - Download it from [ffmpeg.org](https://ffmpeg.org/download.html).
   - Ensure it is added to your System PATH.

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/wemre3131/Serenity-Youtube-Downloader.git
   cd Serenity-Youtube-Downloader-main
   python downloader.py

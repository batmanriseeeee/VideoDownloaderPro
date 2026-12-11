import os
import sys
import json
import queue
import threading
import subprocess
import tkinter as tk
from pathlib import Path
from datetime import datetime
from tkinter import filedialog

import customtkinter as ctk
import yt_dlp


# ---------------- CONFIGURATION ----------------

APP_DIR = Path(__file__).resolve().parent
HISTORY_FILE = APP_DIR / "history.json"

DEFAULT_FOLDER = Path.home() / "Downloads" / "VideoDownloaderPro"

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


# ---------------- DOWNLOAD CONTROL ----------------

class DownloadCancelled(Exception):
    pass


class VideoDownloader(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Video Downloader")
        self.geometry("760x560")
        self.minsize(650, 480)

        self.events = queue.Queue()
        self.cancel_event = threading.Event()
        self.downloading = False

        self.download_dir = str(DEFAULT_FOLDER)
        Path(self.download_dir).mkdir(parents=True, exist_ok=True)

        self.history = self.load_history()

        self.create_ui()
        self.after(100, self.process_events)

    # ---------------- HISTORY ----------------

    def load_history(self):
        try:
            if HISTORY_FILE.exists():
                data = json.loads(
                    HISTORY_FILE.read_text(encoding="utf-8")
                )
                return data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError):
            pass

        return []

    def save_history(self):
        try:
            HISTORY_FILE.write_text(
                json.dumps(self.history, indent=2, ensure_ascii=False),
                encoding="utf-8"
            )
        except OSError as exc:
            self.status.configure(text=f"History save failed: {exc}")

    def add_history(self, title, url, result):
        self.history.insert(0, {
            "title": title,
            "url": url,
            "result": result,
            "date": datetime.now().strftime("%d-%m-%Y %H:%M")
        })

        self.history = self.history[:100]
        self.save_history()
        self.refresh_history()

    # ---------------- INTERFACE ----------------

    def create_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        sidebar = ctk.CTkFrame(self, width=175, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="▶ VIDEO PRO",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(padx=15, pady=(30, 35))

        ctk.CTkButton(
            sidebar,
            text="Downloader",
            command=self.show_downloader
        ).pack(fill="x", padx=12, pady=6)

        ctk.CTkButton(
            sidebar,
            text="Download History",
            command=self.show_history
        ).pack(fill="x", padx=12, pady=6)

        # Main content
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(
            row=0, column=1, sticky="nsew", padx=25, pady=25
        )
        self.content.grid_columnconfigure(0, weight=1)

        self.title_label = ctk.CTkLabel(
            self.content,
            text="Download Video",
            font=ctk.CTkFont(size=27, weight="bold")
        )
        self.title_label.grid(row=0, column=0, sticky="w", pady=(0, 5))

        ctk.CTkLabel(
            self.content,
            text="Paste a video link and choose the quality.",
            text_color="gray"
        ).grid(row=1, column=0, sticky="w", pady=(0, 20))

        self.card = ctk.CTkFrame(self.content, corner_radius=15)
        self.card.grid(row=2, column=0, sticky="ew")
        self.card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self.card,
            text="VIDEO URL"
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(18, 7))

        url_row = ctk.CTkFrame(self.card, fg_color="transparent")
        url_row.grid(row=1, column=0, sticky="ew", padx=18)
        url_row.grid_columnconfigure(0, weight=1)

        self.url_entry = ctk.CTkEntry(
            url_row,
            placeholder_text="Paste your video link here...",
            height=40
        )
        self.url_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        ctk.CTkButton(
            url_row,
            text="Paste",
            width=70,
            command=self.paste_url
        ).grid(row=0, column=1)

        ctk.CTkLabel(
            self.card,
            text="QUALITY"
        ).grid(row=2, column=0, sticky="w", padx=18, pady=(18, 7))

        self.quality = ctk.CTkOptionMenu(
            self.card,
            values=["Best available", "1080p", "720p", "480p", "Audio only"],
            width=190
        )
        self.quality.grid(row=3, column=0, sticky="w", padx=18)

        self.folder_label = ctk.CTkLabel(
            self.card,
            text=f"Save to: {self.download_dir}",
            wraplength=450,
            anchor="w"
        )
        self.folder_label.grid(
            row=4, column=0, sticky="ew", padx=18, pady=(18, 6)
        )

        ctk.CTkButton(
            self.card,
            text="Choose Folder",
            command=self.choose_folder,
            fg_color="transparent",
            border_width=1
        ).grid(row=5, column=0, sticky="w", padx=18, pady=6)

        buttons = ctk.CTkFrame(self.card, fg_color="transparent")
        buttons.grid(row=6, column=0, sticky="ew", padx=18, pady=18)
        buttons.grid_columnconfigure((0, 1), weight=1)

        self.start_button = ctk.CTkButton(
            buttons,
            text="Download Video",
            height=42,
            command=self.start_download
        )
        self.start_button.grid(row=0, column=0, sticky="ew", padx=(0, 5))

        self.cancel_button = ctk.CTkButton(
            buttons,
            text="Cancel",
            height=42,
            fg_color="#9b3030",
            hover_color="#752222",
            command=self.cancel_download,
            state="disabled"
        )
        self.cancel_button.grid(row=0, column=1, sticky="ew", padx=(5, 0))

        self.progress = ctk.CTkProgressBar(self.content, height=12)
        self.progress.grid(row=3, column=0, sticky="ew", pady=(22, 8))
        self.progress.set(0)

        self.status = ctk.CTkLabel(
            self.content,
            text="Ready",
            text_color="gray",
            anchor="w",
            wraplength=520
        )
        self.status.grid(row=4, column=0, sticky="ew")

        self.history_panel = None

    # ---------------- BASIC BUTTONS ----------------

    def paste_url(self):
        try:
            text = self.clipboard_get().strip()
            self.url_entry.delete(0, "end")
            self.url_entry.insert(0, text)
        except tk.TclError:
            self.status.configure(text="Clipboard is empty.")

    def choose_folder(self):
        folder = filedialog.askdirectory(
            title="Choose download folder",
            initialdir=self.download_dir
        )

        if folder:
            self.download_dir = folder
            self.folder_label.configure(text=f"Save to: {folder}")

    def show_downloader(self):
        if self.history_panel:
            self.history_panel.destroy()
            self.history_panel = None

        self.title_label.configure(text="Download Video")
        self.card.grid()
        self.progress.grid()
        self.status.grid()

    def show_history(self):
        self.card.grid_remove()
        self.progress.grid_remove()
        self.status.grid_remove()

        if self.history_panel:
            self.history_panel.destroy()

        self.title_label.configure(text="Download History")

        self.history_panel = ctk.CTkScrollableFrame(
            self.content, corner_radius=12
        )
        self.history_panel.grid(row=2, column=0, sticky="nsew")

        self.refresh_history()

    def refresh_history(self):
        if not self.history_panel:
            return

        for widget in self.history_panel.winfo_children():
            widget.destroy()

        if not self.history:
            ctk.CTkLabel(
                self.history_panel,
                text="No downloads yet."
            ).pack(pady=20)
            return

        for item in self.history:
            row = ctk.CTkFrame(self.history_panel)
            row.pack(fill="x", padx=5, pady=5)

            ctk.CTkLabel(
                row,
                text=item["title"],
                anchor="w",
                wraplength=440
            ).pack(fill="x", padx=10, pady=(8, 2))

            ctk.CTkLabel(
                row,
                text=f'{item["result"]} • {item["date"]}',
                text_color="gray",
                anchor="w"
            ).pack(fill="x", padx=10, pady=(0, 8))

    # ---------------- DOWNLOAD ----------------

    def start_download(self):
        if self.downloading:
            return

        url = self.url_entry.get().strip()

        if not url.startswith(("https://", "http://")):
            self.status.configure(text="Please enter a valid HTTP/HTTPS URL.")
            return

        self.cancel_event.clear()
        self.downloading = True

        self.start_button.configure(state="disabled")
        self.cancel_button.configure(state="normal")
        self.progress.set(0)
        self.status.configure(text="Connecting...")

        threading.Thread(
            target=self.download_worker,
            args=(url, self.quality.get(), self.download_dir),
            daemon=True
        ).start()

    def cancel_download(self):
        if self.downloading:
            self.cancel_event.set()
            self.cancel_button.configure(state="disabled")
            self.status.configure(text="Cancelling download...")

    def download_worker(self, url, quality, folder):
        title = "Video"
        result = "Failed"

        try:
            Path(folder).mkdir(parents=True, exist_ok=True)

            if quality == "Audio only":
                fmt = "bestaudio/best"
            elif quality == "Best available":
                fmt = "bestvideo*+bestaudio/best"
            else:
                height = int(quality.replace("p", ""))
                fmt = (
                    f"bestvideo[height<={height}]+bestaudio/"
                    f"best[height<={height}]"
                )

            def progress_hook(data):
                if self.cancel_event.is_set():
                    raise DownloadCancelled("Download cancelled by user.")

                if data.get("status") == "downloading":
                    total = (
                        data.get("total_bytes")
                        or data.get("total_bytes_estimate")
                    )
                    downloaded = data.get("downloaded_bytes", 0)

                    percent = downloaded / total if total else 0
                    speed = data.get("_speed_str") or "Calculating..."
                    eta = data.get("_eta_str") or "Calculating..."

                    self.events.put((
                        "progress",
                        percent,
                        f"{percent:.1%} • Speed: {speed} • ETA: {eta}"
                    ))

                elif data.get("status") == "finished":
                    self.events.put((
                        "progress", 1, "Merging or processing video..."
                    ))

            def check_cancelled():
                if self.cancel_event.is_set():
                    raise DownloadCancelled("Download cancelled by user.")

            opts = {
                "format": fmt,
                "outtmpl": str(
                    Path(folder) / "%(title).180B [%(id)s].%(ext)s"
                ),
                "noplaylist": True,
                "progress_hooks": [progress_hook],
                "match_filter": lambda info, *, incomplete:
                    check_cancelled() or None,
                "retries": 3,
                "fragment_retries": 3,
                "windowsfilenames": True,
                "quiet": True,
                "no_warnings": True,
                "merge_output_format": "mp4",
            }

            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                title = info.get("title", "Video")

            check_cancelled()
            result = "Completed"
            self.events.put(("finished", title, url, result))

        except Exception as exc:
            if self.cancel_event.is_set() or isinstance(exc, DownloadCancelled):
                result = "Cancelled"
                self.events.put(("cancelled", title, url, result))
            else:
                self.events.put(("error", str(exc), title, url))

    # ---------------- UI EVENTS ----------------

    def process_events(self):
        try:
            while True:
                event = self.events.get_nowait()
                kind = event[0]

                if kind == "progress":
                    _, percent, text = event
                    self.progress.set(max(0, min(1, percent)))
                    self.status.configure(text=text)

                elif kind == "finished":
                    _, title, url, result = event
                    self.progress.set(1)
                    self.status.configure(text="Download completed!")
                    self.add_history(title, url, result)
                    self.finish_download()

                elif kind == "cancelled":
                    _, title, url, result = event
                    self.status.configure(text="Download cancelled.")
                    self.add_history(title, url, result)
                    self.finish_download()

                elif kind == "error":
                    _, error, title, url = event
                    self.status.configure(text="Download failed. See error.")
                    self.add_history(title, url, "Failed")
                    self.finish_download()

                    dialog = ctk.CTkToplevel(self)
                    dialog.title("Download Error")
                    dialog.geometry("480x260")

                    ctk.CTkLabel(
                        dialog,
                        text="Download failed",
                        font=ctk.CTkFont(size=18, weight="bold")
                    ).pack(pady=12)

                    box = ctk.CTkTextbox(dialog, width=440, height=175)
                    box.pack(padx=15, pady=8)
                    box.insert("1.0", error)
                    box.configure(state="disabled")

        except queue.Empty:
            pass

        if self.winfo_exists():
            self.after(100, self.process_events)

    def finish_download(self):
        self.downloading = False
        self.start_button.configure(state="normal")
        self.cancel_button.configure(state="disabled")


if __name__ == "__main__":
    app = VideoDownloader()
    app.mainloop()
# 🎬 VideoDownloaderPro

A modern desktop video downloader built with Python, CustomTkinter, and yt-dlp. Download online videos through a simple graphical interface with quality selection and download history.

## ✨ Features

- **Modern GUI:** Clean desktop interface built with CustomTkinter.
- **Video Downloads:** Download videos using yt-dlp.
- **Quality Selection:** Choose your preferred video quality.
- **Download History:** Keep track of previous downloads.
- **Windows Executable:** Run the application without manually installing Python.
- **Simple Interface:** Easy-to-use interface for downloading videos.
- **Download Management:** Save downloaded videos locally.

## 📸 Screenshots

<!-- Add application screenshots here -->

Example:

```markdown
![Application Screenshot](screenshots/main.png)
```

## 💻 Installation (Windows)

### Option 1: Download the Executable

1. Visit the [Releases](../../releases) section of this repository.
2. Download `VideoDownloader.exe` if a release is available.
3. Open the downloaded executable.
4. Start downloading videos.

No separate Python installation is required when using the packaged executable.

### Option 2: Run from Source Code

**Prerequisites**

- Windows 10/11
- Python
- Git (optional)

**Step 1: Clone the repository**

```bash
git clone https://github.com/batmanriseeeee/VideoDownloaderPro.git
```

**Step 2: Open the project directory**

```bash
cd VideoDownloaderPro
```

**Step 3: Create a virtual environment**

```bash
python -m venv .venv
```

**Step 4: Activate the environment**

PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

**Step 5: Install dependencies**

```bash
pip install -r requirements.txt
```

**Step 6: Run the application**

```bash
python main.py
```

## 🚀 How to Use

1. Launch VideoDownloaderPro.
2. Copy the URL of the video you want to download.
3. Paste the URL into the application.
4. Select your preferred video quality.
5. Start the download.
6. Find your downloaded video in the download folder.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| CustomTkinter | Modern graphical user interface |
| yt-dlp | Video downloading engine |
| PyInstaller | Windows executable packaging |

## 📦 Build Your Own EXE

You can build the Windows executable from the source code.

**Step 1: Install dependencies**

```bash
pip install -r requirements.txt
```

**Step 2: Install PyInstaller**

```bash
pip install pyinstaller
```

**Step 3: Build the application**

```bash
pyinstaller VideoDownloader.spec
```

After the build completes, check the `dist` directory for the generated executable.

## 📁 Project Structure

```text
VideoDownloaderPro/
│
├── main.py                 # Main application
├── requirements.txt        # Python dependencies
├── VideoDownloader.spec    # PyInstaller configuration
├── history.json            # Download history
│
├── downloads/              # Downloaded videos
├── assets/                 # Application assets (if included)
├── build/                  # Build files
├── dist/                   # Generated executable
│
└── README.md               # Project documentation
```

## 🔧 Troubleshooting

**Application does not start**

- Make sure you are using the correct executable.
- Try running the application from the terminal.
- Check whether Windows security software is blocking execution.

**Download fails**

- Verify that the video URL is valid.
- Check your internet connection.
- Make sure the video is publicly accessible.
- Update yt-dlp to the latest compatible version.

```bash
pip install --upgrade yt-dlp
```

**FFmpeg issues**

Some video and audio formats require FFmpeg for merging or processing. If you encounter related errors, install FFmpeg and ensure it is available in your system PATH.

## 🔒 Disclaimer

This project is intended for educational and personal use.

Users are responsible for complying with the terms of service of the websites they access and respecting copyright laws. Only download content that they have permission to download.

## 👨‍💻 Developer

**Anshul Boriwar**

GitHub: [@batmanriseeeee](https://github.com/batmanriseeeee)

---

⭐ If you find this project useful, consider giving it a star on GitHub!

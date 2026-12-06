# 3DS QR Codes — desktop app (Windows & macOS)

Ported from [arthur-dnts/3ds-qrcode-generator](https://github.com/arthur-dnts/3ds-qrcode-generator)
(original was Windows-only) to run on **Windows and macOS**.

Paste any `http(s)` URL and hit **Create** — the QR appears on screen for the
3DS to scan with **FBI → Remote Install → Scan QR Code**.

- Google Drive share links (`drive.google.com/file/d/<ID>/view`) are
  auto-rewritten to a direct download URL.
- Any other `http(s)` URL is used as-is, so NAS-hosted `.cia` files work too.

## Run from source

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install customtkinter pyqrcode pypng pillow
python 3ds-qr-codes.py
```

> **macOS:** use a Python from [python.org](https://www.python.org/downloads/)
> (3.12+). Homebrew Python ships without `tkinter` and the system Python's
> Tk 8.5 is too old for CustomTkinter; the python.org installer bundles Tk 8.6.

## Build a standalone binary

- **Windows:**
  ```bash
  pyinstaller --onefile --windowed --icon assets/icon.ico --add-data "assets;assets" 3ds-qr-codes.py
  ```
- **macOS:**
  ```bash
  # icon.icns from assets/icone-grande.png:
  sips -s format png assets/icone-grande.png --out icon-1024.png
  mkdir icon.iconset && sips -z 16 16 icon-1024.png --out icon.iconset/icon_16x16.png
  sips -z 32 32 icon-1024.png --out icon.iconset/icon_16x16@2x.png
  sips -z 32 32 icon-1024.png --out icon.iconset/icon_32x32.png
  sips -z 64 64 icon-1024.png --out icon.iconset/icon_32x32@2x.png
  sips -z 128 128 icon-1024.png --out icon.iconset/icon_128x128.png
  sips -z 256 256 icon-1024.png --out icon.iconset/icon_128x128@2x.png
  sips -z 256 256 icon-1024.png --out icon.iconset/icon_256x256.png
  sips -z 512 512 icon-1024.png --out icon.iconset/icon_256x256@2x.png
  sips -z 512 512 icon-1024.png --out icon.iconset/icon_512x512.png
  cp icon-1024.png icon.iconset/icon_512x512@2x.png
  iconutil -c icns icon.iconset -o icon.icns
  pyinstaller --windowed --icon icon.icns --add-data "assets:assets" --collect-all customtkinter 3ds-qr-codes.py
  ```

## Smoke test

`python 3ds-qr-codes.py --smoke-test` opens the window and closes it after
2.5 s — exit code 0 means the GUI initialised cleanly.

# 3DS QR Server

Serve your 3DS `.cia` library with QR codes so a 3DS can install games directly over the network — no SD card juggling, no double storage.

Fork/port of [arthur-dnts/3ds-qrcode-generator](https://github.com/arthur-dnts/3ds-qrcode-generator) (MIT), extended with:

- **Docker server** — a web page listing every `.cia` in a folder, each with a scannable QR + direct link. Drop files in, refresh, done (no restart, no cache).
- **Cross-platform desktop app** — the original CustomTkinter tool, ported to run on **Windows and macOS** (original was Windows-only).

## How it works

1. Open the server page from any device on your network (phone, PC).
2. On the 3DS: **FBI → Remote Install → Scan QR Code**.
3. Scan the QR on screen — the 3DS downloads the `.cia` straight from your server and installs it.

QR URLs are derived from the `Host` header, so open the page from any address the 3DS can reach (LAN IP or domain) and the QR matches it. The 3DS has old TLS — prefer plain HTTP on your LAN.

## Docker (recommended)

```bash
docker run -d --name 3ds-qr-server --restart unless-stopped -p 8789:8000 \
  -v /path/to/your/cias:/data:ro \
  ghcr.io/gnolnos/3ds-qr-server:latest
```

Then open `http://<host>:8789/`.

| Env | Default | Description |
|-----|---------|-------------|
| `CIA_DIR` | `/data` | Folder containing `.cia` files |
| `PORT` | `8000` | Container port |

- Files are listed fresh on every request — **add a `.cia` and refresh, no restart needed**.
- Downloads support HTTP Range (FBI can resume).
- Build locally: `docker build -t 3ds-qr-server ./app`

### Unraid

Install from **Community Applications** (template: `3ds-qr-server`) or add the template repo `https://github.com/gnolnos/unraid-templates`. Mount your CIA share at `/data` (read-only is fine).

### MOS Hub

Add `https://github.com/gnolnos/mos-hub-templates` in **Settings → System Configuration → MOS Hub Settings**, then deploy **3DS QR Server** from **Docker → MOS Hub**.

## Desktop app (Windows / macOS)

```bash
cd desktop
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install customtkinter pyqrcode pypng pillow
python 3ds-qr-codes.py
```

Paste any `http(s)` URL (Google Drive links are auto-rewritten to direct download) and hit **Create** — the QR appears on screen for the 3DS to scan.

> **macOS note:** use a Python from [python.org](https://www.python.org/downloads/) (3.12+). Homebrew Python ships without `tkinter` and the system Python's Tk 8.5 is too old for CustomTkinter; the python.org installer bundles Tk 8.6.

### Build a standalone binary

- **Windows:** `pyinstaller --onefile --windowed --icon assets/icon.ico --add-data "assets;assets" 3ds-qr-codes.py`
- **macOS:** `pyinstaller --windowed --icon icon.icns --add-data "assets:assets" --collect-all customtkinter 3ds-qr-codes.py` (build `icon.icns` from `assets/icone-grande.png` via `sips` + `iconutil`)

## License

[MIT](LICENSE) — original app by [arthur-dnts](https://github.com/arthur-dnts), MIT.

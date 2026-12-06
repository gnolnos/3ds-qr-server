#!/usr/bin/env python3
"""3DS CIA QR Server — serve .cia files + QR codes for FBI install.

FBI on the 3DS: Remote Install -> Scan QR Code -> points at /cia/<file>.
QR URLs are derived from the Host header, so open the page from any
address the 3DS can reach (LAN IP or domain) and the QR matches it.
"""
import io
import os
from pathlib import Path

import qrcode
from flask import Flask, abort, render_template_string, request, send_file

DATA_DIR = Path(os.environ.get("CIA_DIR", "/data"))
PORT = int(os.environ.get("PORT", "8000"))

app = Flask(__name__)

HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>3DS CIA QR Server</title>
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: -apple-system, "Segoe UI", Roboto, sans-serif;
         background: #0f1419; color: #e6edf3; }
  header { padding: 24px 28px 8px; }
  h1 { margin: 0; font-size: 22px; color: #208097; }
  p.sub { margin: 4px 0 0; color: #8b949e; font-size: 13px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
          gap: 16px; padding: 20px 28px 40px; }
  .card { background: #161b22; border: 1px solid #21262d; border-radius: 10px;
          padding: 16px; display: flex; flex-direction: column; align-items: center; gap: 10px; }
  .card img.qr { width: 200px; height: 200px; image-rendering: pixelated;
                 background: #fff; border-radius: 6px; padding: 6px; }
  .name { font-size: 13px; font-weight: 600; text-align: center; word-break: break-all;
          line-height: 1.35; min-height: 36px; }
  .size { color: #8b949e; font-size: 12px; }
  a.dl { color: #58a6ff; font-size: 12px; text-decoration: none; }
  a.dl:hover { text-decoration: underline; }
  .empty { padding: 60px 28px; color: #8b949e; text-align: center; }
</style>
</head>
<body>
<header>
  <h1>3DS CIA QR Server</h1>
  <p class="sub">{{ count }} game(s) — scan a QR with FBI (Remote Install → Scan QR Code)</p>
</header>
{% if cards %}
<div class="grid">
  {% for c in cards %}
  <div class="card">
    <img class="qr" src="/qr/{{ c.name }}" alt="QR">
    <div class="name">{{ c.name }}</div>
    <div class="size">{{ c.size }}</div>
    <a class="dl" href="/cia/{{ c.name }}">Direct link</a>
  </div>
  {% endfor %}
</div>
{% else %}
<div class="empty">No .cia files found in {{ data_dir }}. Mount your CIA folder at /data.</div>
{% endif %}
</body>
</html>
"""


def cia_files():
    if not DATA_DIR.is_dir():
        return []
    return sorted(p for p in DATA_DIR.iterdir() if p.is_file() and p.suffix.lower() == ".cia")


def human_size(n):
    for unit in ("B", "KiB", "MiB", "GiB"):
        if n < 1024 or unit == "GiB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{n} B"
        n /= 1024


@app.route("/")
def index():
    files = cia_files()
    cards = [{"name": p.name, "size": human_size(p.stat().st_size)} for p in files]
    return render_template_string(HTML, cards=cards, count=len(files), data_dir=DATA_DIR)


@app.route("/qr/<path:name>")
def qr(name):
    p = DATA_DIR / name
    if not p.is_file():
        abort(404)
    url = f"{request.host_url.rstrip('/')}/cia/{name}"
    img = qrcode.make(url, box_size=10, border=2)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png", max_age=3600)


@app.route("/cia/<path:name>")
def cia(name):
    p = DATA_DIR / name
    if not p.is_file():
        abort(404)
    return send_file(p, mimetype="application/octet-stream", conditional=True)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)

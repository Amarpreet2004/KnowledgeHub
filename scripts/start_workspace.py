"""Start the current workspace on an available local port."""

import argparse
from pathlib import Path
import socket
import threading
import time
import urllib.error
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parents[1]
HOST = "127.0.0.1"


def available_port(first):
    for port in range(first, min(first + 10, 65536)):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind((HOST, port))
                return port
            except OSError:
                continue
    raise RuntimeError("No available local port found.")


def open_when_ready(url):
    for _ in range(120):
        try:
            with urllib.request.urlopen(url + "health", timeout=1) as response:
                if response.status == 200:
                    webbrowser.open(url)
                    return
        except (OSError, urllib.error.URLError):
            time.sleep(0.5)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("Port must be between 1 and 65535.")
    port = available_port(args.port)
    url = f"http://{HOST}:{port}/"
    print(f"KnowledgeHub workspace: {url}", flush=True)
    if port != args.port:
        print("The requested port is busy. Use the address above.", flush=True)
    if not args.no_browser:
        threading.Thread(target=open_when_ready, args=(url,), daemon=True).start()
    import uvicorn
    uvicorn.run("knowledgehub.api.main:app", host=HOST, port=port,
                reload=True, reload_dirs=[str(ROOT / "src")])


if __name__ == "__main__":
    main()

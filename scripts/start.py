"""Inicia a aplicação em uma única porta, com o frontend compilado."""
import argparse
import os
from pathlib import Path
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("A porta deve estar entre 1 e 65535.")
    with socket.socket() as probe:
        try:
            probe.bind(("127.0.0.1", args.port))
        except OSError:
            print(f"Porta {args.port} ocupada. Use start.bat --port 8001.", file=sys.stderr)
            return 1
    npm = "npm.cmd" if os.name == "nt" else "npm"
    print("Compilando frontend...", flush=True)
    try:
        subprocess.run([npm, "run", "build"], cwd=ROOT / "frontend", check=True)
    except (OSError, subprocess.CalledProcessError):
        print("Falha na compilação. Verifique Node.js e execute npm ci em frontend.", file=sys.stderr)
        return 1
    url = f"http://127.0.0.1:{args.port}"
    local_http = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def open_when_ready():
        for _ in range(120):
            try:
                with local_http.open(url + "/api/v1/health", timeout=2):
                    webbrowser.open(url)
                    return
            except OSError:
                time.sleep(0.5)

    if not args.no_browser:
        threading.Thread(target=open_when_ready, daemon=True).start()
    print(f"Clarium em {url} | Ctrl+C para encerrar", flush=True)
    try:
        os.chdir(ROOT / "backend")
        sys.path.insert(0, str(ROOT / "backend"))
        import uvicorn
        uvicorn.run("app.main:app", host="127.0.0.1", port=args.port)
        return 0
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())

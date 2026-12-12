"""Desktop version of Vocolet: serves index.html to an Edge app window, then stops.

Only this PC can reach the server, and it logs nothing. Extra command line
arguments are passed on to Edge (used for testing).
"""
import ctypes
from ctypes import wintypes
import http.client
import os
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = 8791  # fixed, so Edge remembers the microphone permission
PAGE = Path(__file__).with_name("index.html")
ICON = Path(__file__).with_name("vocolet.ico")
TITLE = "Vocolet voice recorder"  # the page title, which is also the window title


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            return self.send_error(404)
        body = PAGE.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class Server(ThreadingHTTPServer):
    allow_reuse_address = False  # on Windows, reuse would let two programs share the port


def fail(text):
    ctypes.windll.user32.MessageBoxW(None, text, "Vocolet", 0x10)
    sys.exit(1)


def find_edge():
    for variable in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
        exe = Path(os.environ.get(variable, ""), "Microsoft", "Edge", "Application", "msedge.exe")
        if exe.is_file():
            return str(exe)


def already_running():
    try:
        connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=3)
        connection.request("GET", "/")
        return b"<title>Vocolet" in connection.getresponse().read()
    except (OSError, http.client.HTTPException):
        return False


def sharpen_icon():
    """Gives the app window an icon drawn for the exact taskbar size.

    Edge would otherwise scale the page icon, which looks fuzzy. Edge can set its
    own icon again at any time, so this keeps checking.
    """
    user32 = ctypes.WinDLL("user32")
    user32.LoadImageW.restype = wintypes.HANDLE
    user32.LoadImageW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR, wintypes.UINT, ctypes.c_int, ctypes.c_int, wintypes.UINT]
    user32.FindWindowExW.restype = wintypes.HWND
    user32.FindWindowExW.argtypes = [wintypes.HWND, wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR]
    user32.SendMessageW.restype = wintypes.LPARAM
    user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.SetProcessDPIAware()
    scale = user32.GetDpiForSystem() / 96
    # (which icon, size): the taskbar draws 24 px and the title bar 16 px, times screen scaling.
    icons = [(kind, user32.LoadImageW(None, str(ICON), 1, round(base * scale), round(base * scale), 0x10))
             for kind, base in ((1, 24), (0, 16))]
    while True:
        window = None
        while window := user32.FindWindowExW(None, window, "Chrome_WidgetWin_1", TITLE):
            for kind, icon in icons:
                if icon and user32.SendMessageW(window, 0x7F, kind, 0) != icon:  # WM_GETICON
                    user32.SendMessageW(window, 0x80, kind, icon)               # WM_SETICON
        time.sleep(1)


def main():
    edge = find_edge() or fail("Microsoft Edge was not found, so the app window cannot open.")
    try:
        server = Server(("127.0.0.1", PORT), Handler)
    except OSError:
        if not already_running():
            fail(f"Another program is using port {PORT}. Close it and start Vocolet again.")
        server = None  # the first copy serves this window too
    if server:
        threading.Thread(target=server.serve_forever, daemon=True).start()

    # Its own profile, separate from your normal Edge.
    profile = Path(os.environ["LOCALAPPDATA"], "Vocolet", "edge")
    threading.Thread(target=sharpen_icon, daemon=True).start()
    subprocess.run([
        edge,
        f"--app=http://127.0.0.1:{PORT}/",
        f"--user-data-dir={profile}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-sync",
        "--disable-background-mode",
        "--disable-background-networking",
        *sys.argv[1:],
    ])
    if server:
        # Edge sometimes restarts itself as a new process, which ends the call above early.
        # It holds "lockfile" in its profile for as long as it is really running.
        time.sleep(3)
        while (profile / "lockfile").exists():
            time.sleep(1)
        server.shutdown()


if __name__ == "__main__":
    main()

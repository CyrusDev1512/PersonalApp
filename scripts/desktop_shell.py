"""Edge app-window launcher shared by the desktop apps (no Facebook code here)."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from scripts.desktop_window import BrowserWindowTracker, focus_process, wait_for_window_close


def desktop_event(root, event, **fields):
    """Small lifecycle-only diagnostic ring; never accepts requests or credentials."""
    allowed = {'browser_pid', 'port', 'exception_type'}
    entry = {'event': event, 'time': int(time.time()), 'launcher_pid': os.getpid()}
    entry.update({key: value for key, value in fields.items() if key in allowed})
    try:
        path = Path(root) / 'desktop-events.jsonl'
        rows = path.read_text(encoding='utf-8').splitlines()[-63:] if path.exists() else []
        rows.append(json.dumps(entry))
        path.write_text('\n'.join(rows) + '\n', encoding='utf-8')
    except OSError:
        pass  # Diagnostics must never stop the app.


def edge_path():
    for base in (os.environ.get("PROGRAMFILES(X86)"), os.environ.get("PROGRAMFILES"),
                 os.environ.get("LOCALAPPDATA")):
        if base:
            path = Path(base) / "Microsoft/Edge/Application/msedge.exe"
            if path.is_file():
                return path
    return None


def show_error(title, message):
    import tkinter as tk
    from tkinter import messagebox
    window = tk.Tk()
    window.withdraw()
    messagebox.showerror(title, message)
    window.destroy()


def run_window(state_root: Path, start_server, *, title: str, on_close=None) -> int:
    """Single-instance Edge --app window over a loopback server.

    ``start_server()`` returns a started-able ThreadingHTTPServer; ``on_close``
    runs after the window closes and before the server stops.
    """
    import msvcrt
    state_root = Path(state_root)
    lock_file = server = None
    owns_lock = False
    runtime_file = state_root / 'desktop-runtime.json'
    try:
        edge = edge_path()
        if not edge:
            raise RuntimeError('Cần Microsoft Edge để mở cửa sổ ứng dụng. Hãy cài Edge rồi mở lại.')
        state_root.mkdir(parents=True, exist_ok=True)
        lock_file = (state_root / 'desktop.lock').open('a+b')
        if lock_file.seek(0, 2) == 0:
            lock_file.write(b'0')
            lock_file.flush()
        lock_file.seek(0)
        try:
            msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
            owns_lock = True
        except OSError:
            for _ in range(150):
                try:
                    runtime = json.loads(runtime_file.read_text(encoding='utf-8'))
                    if focus_process(int(runtime['browser_pid'])):
                        return 0
                except (OSError, ValueError, KeyError, TypeError):
                    pass
                time.sleep(.2)
            raise RuntimeError('Ứng dụng đang khởi động hoặc bản cũ còn chạy. Đóng bản cũ rồi mở lại.')
        runtime_file.unlink(missing_ok=True)
        desktop_event(state_root, 'desktop_started')
        server = start_server()
        threading.Thread(target=server.serve_forever, daemon=True).start()
        address = f'http://127.0.0.1:{server.server_port}/'
        with tempfile.TemporaryDirectory(prefix='app-window-', dir=state_root, ignore_cleanup_errors=True) as profile:
            browser = subprocess.Popen([str(edge), '--app=' + address, '--user-data-dir=' + profile,
                                        '--no-first-run', '--no-default-browser-check',
                                        '--disable-background-mode', '--window-size=1280,800'],
                                       creationflags=subprocess.CREATE_NO_WINDOW)
            tracker = BrowserWindowTracker(browser.pid)

            def ready(pid):
                runtime_file.write_text(json.dumps({'browser_pid': pid, 'port': server.server_port,
                                                    'launcher_pid': os.getpid()}), encoding='utf-8')
                desktop_event(state_root, 'browser_ready', browser_pid=pid, port=server.server_port)
            try:
                wait_for_window_close(browser, ready, find_windows=tracker)
                desktop_event(state_root, 'app_window_closed', browser_pid=tracker.active_pid)
                if on_close:
                    on_close()
            finally:
                if browser.poll() is None:
                    try:
                        browser.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        browser.terminate()
                        browser.wait(timeout=10)
        return 0
    except Exception as exc:
        desktop_event(state_root, 'desktop_error' if owns_lock else 'reuse_error', exception_type=type(exc).__name__)
        message = str(exc) if isinstance(exc, RuntimeError) else 'Không mở được ứng dụng. Kiểm tra quyền ghi thư mục và giải nén đầy đủ rồi thử lại.'
        show_error(title, message)
        return 1
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
            desktop_event(state_root, 'backend_stopped')
        if owns_lock:
            runtime_file.unlink(missing_ok=True)
        if lock_file is not None:
            lock_file.close()

"""Where the Meta Business app keeps its data.

- portable: a ``data`` folder next to the exe exists -> use it (master password).
- machine:  otherwise ``%LOCALAPPDATA%\\CommentLab\\meta`` (DPAPI).
``COMMENTLAB_DATA`` overrides the location (development, tests) and keeps the
mode rule: the override folder is portable only if it has a ``portable`` marker.
"""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path

DB_NAME = 'commentlab.sqlite3'


@dataclass(frozen=True)
class DataLocation:
    path: Path
    mode: str  # 'machine' | 'portable'

    @property
    def db(self) -> Path:
        return self.path / DB_NAME


def app_dir() -> Path:
    if getattr(sys, 'frozen', False) or '__compiled__' in globals():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


def asset_dir() -> Path:
    """Folder holding ui-meta/ (PyInstaller extracts to _MEIPASS, Nuitka keeps it beside the exe)."""
    return Path(getattr(sys, '_MEIPASS', app_dir()))


def locate(base: Path | None = None, env: dict | None = None) -> DataLocation:
    env = os.environ if env is None else env
    override = env.get('COMMENTLAB_DATA')
    if override:
        path = Path(override)
        return DataLocation(path, 'portable' if (path / 'portable').exists() else 'machine')
    base = Path(base) if base is not None else app_dir()
    if (base / 'data').is_dir():
        return DataLocation(base / 'data', 'portable')
    local = env.get('LOCALAPPDATA') or str(Path.home() / 'AppData' / 'Local')
    return DataLocation(Path(local) / 'CommentLab' / 'meta', 'machine')

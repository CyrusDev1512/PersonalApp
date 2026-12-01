"""Windows-local protection helpers shared by both desktop products.

No Facebook, cookie or network code may be imported here: the Meta Business
build includes this module, the cookie modules are excluded from it.
"""
import ctypes
from ctypes import wintypes
import os
import re
import subprocess


def crypt(data, decrypt=False):
    """DPAPI protect/unprotect for the current Windows user (CRYPTPROTECT_UI_FORBIDDEN)."""
    if os.name != 'nt':
        raise OSError('Kho phiên yêu cầu Windows DPAPI.')
    class Blob(ctypes.Structure):
        _fields_ = [('size', wintypes.DWORD), ('data', ctypes.POINTER(ctypes.c_ubyte))]
    buf = ctypes.create_string_buffer(data)
    source = Blob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_ubyte)))
    output = Blob()
    api = ctypes.windll.crypt32.CryptUnprotectData if decrypt else ctypes.windll.crypt32.CryptProtectData
    if not api(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(output)):
        raise OSError('Không mở được kho phiên Windows. Không ghi đè dữ liệu.')
    try:
        return ctypes.string_at(output.data, output.size)
    finally:
        ctypes.windll.kernel32.LocalFree(output.data)


def protect_directory(path):
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    if os.name == "nt":
        # Limit newly generated credential files to the current Windows user.
        who = subprocess.run(["whoami", "/user", "/fo", "csv", "/nh"], capture_output=True, check=True, text=True)
        sid = re.search(r"S-1-\d+(?:-\d+)+", who.stdout)
        if not sid:
            raise OSError("Unable to determine Windows identity")
        subprocess.run(["icacls", str(path), "/inheritance:r", "/grant:r",
                        "*" + sid.group(0) + ":(OI)(CI)F"], capture_output=True, check=True)
    else:
        path.chmod(0o700)

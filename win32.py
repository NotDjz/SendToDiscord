"""Everything that touches Win32: DPI, the title bar, the system theme, one instance, files dropped on the window
(WM_DROPFILES) and files forwarded by a second launch (WM_COPYDATA)."""

import ctypes
import winreg
from collections.abc import Callable
from ctypes import wintypes

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
shell32 = ctypes.WinDLL("shell32", use_last_error=True)

# Explicit types: a 64-bit handle or pointer passed as a plain int is truncated.
LRESULT = wintypes.LPARAM
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
user32.SetWindowLongPtrW.restype = ctypes.c_void_p
user32.SetWindowLongPtrW.argtypes = (wintypes.HWND, ctypes.c_int, ctypes.c_void_p)
user32.CallWindowProcW.restype = LRESULT
user32.CallWindowProcW.argtypes = (ctypes.c_void_p, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
user32.FindWindowW.restype = wintypes.HWND
user32.FindWindowW.argtypes = (wintypes.LPCWSTR, wintypes.LPCWSTR)
user32.SendMessageW.restype = LRESULT
user32.SendMessageW.argtypes = (wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
user32.ShowWindow.argtypes = (wintypes.HWND, ctypes.c_int)
user32.SetForegroundWindow.argtypes = (wintypes.HWND,)
shell32.DragAcceptFiles.argtypes = (wintypes.HWND, wintypes.BOOL)
shell32.DragQueryFileW.restype = wintypes.UINT
shell32.DragQueryFileW.argtypes = (wintypes.HANDLE, wintypes.UINT, wintypes.LPWSTR, wintypes.UINT)
shell32.DragFinish.argtypes = (wintypes.HANDLE,)
kernel32.CreateMutexW.restype = wintypes.HANDLE
dwmapi = ctypes.WinDLL("dwmapi")
dwmapi.DwmSetWindowAttribute.argtypes = (wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD)
kernel32.CreateMutexW.argtypes = (ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR)

GWLP_WNDPROC = -4
WM_DROPFILES = 0x0233
WM_COPYDATA = 0x004A
ERROR_ALREADY_EXISTS = 183
FORWARD_TAG = 0x53544446  # "STDF": marks our WM_COPYDATA, anything else is ignored


class COPYDATASTRUCT(ctypes.Structure):
    _fields_ = (("dwData", ctypes.c_size_t), ("cbData", wintypes.DWORD), ("lpData", ctypes.c_void_p))


def enable_dpi_awareness() -> None:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass


def system_theme() -> str:
    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
        ) as k:
            light = winreg.QueryValueEx(k, "AppsUseLightTheme")[0]
    except OSError:
        return "light"
    return "light" if light else "dark"


def title_bar(hwnd: int, dark: bool) -> None:
    value = ctypes.c_int(int(dark))
    dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(value), ctypes.sizeof(value))  # immersive dark


def window_handle(root) -> int:
    """The Win32 window of a Tk root: Tk's wrapper, which carries the title and receives dropped files."""
    root.update_idletasks()
    return int(root.wm_frame(), 16)


def single_instance(name: str) -> bool:
    """Claim a named mutex, held until the process exits; False if another process already holds it."""
    kernel32.CreateMutexW(None, False, name)
    return ctypes.get_last_error() != ERROR_ALREADY_EXISTS


def forward_files(title: str, paths: list[str]) -> bool:
    """Hand paths to the open window titled `title` and bring it to the front. False if there is none, or if it did
    not take them: only a Tk window (class TkTopLevel) with a FileReceiver answers 1, not a message box or an
    Explorer folder of the same name."""
    hwnd = user32.FindWindowW("TkTopLevel", title)
    if not hwnd:
        return False
    data = ctypes.create_unicode_buffer("\0".join(paths))
    cds = COPYDATASTRUCT(FORWARD_TAG, ctypes.sizeof(data), ctypes.cast(data, ctypes.c_void_p))
    if user32.SendMessageW(hwnd, WM_COPYDATA, 0, ctypes.addressof(cds)) != 1:
        return False
    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    user32.SetForegroundWindow(hwnd)
    return True


class FileReceiver:
    """Subclasses a window so that files dropped on it, or forwarded to it, reach on_files(list of paths). It runs
    on the thread of the window's message loop. Keep the object alive while the window exists."""

    def __init__(self, hwnd: int, on_files: Callable[[list[str]], None]):
        self.hwnd, self.on_files = hwnd, on_files
        self._proc = WNDPROC(self._wndproc)  # referenced here, or it is garbage-collected while Windows calls it
        self._old = user32.SetWindowLongPtrW(hwnd, GWLP_WNDPROC, ctypes.cast(self._proc, ctypes.c_void_p))
        shell32.DragAcceptFiles(hwnd, True)

    def _wndproc(self, hwnd, msg, wparam, lparam):
        if msg == WM_DROPFILES:
            self.on_files(_dropped(wparam))
            return 0
        if msg == WM_COPYDATA:
            cds = COPYDATASTRUCT.from_address(lparam)
            if cds.dwData == FORWARD_TAG:
                text = ctypes.wstring_at(cds.lpData, cds.cbData // ctypes.sizeof(ctypes.c_wchar)).rstrip("\0")
                self.on_files([p for p in text.split("\0") if p])
                return 1
        return user32.CallWindowProcW(self._old, hwnd, msg, wparam, lparam)

    def close(self) -> None:
        shell32.DragAcceptFiles(self.hwnd, False)
        user32.SetWindowLongPtrW(self.hwnd, GWLP_WNDPROC, self._old)


def _dropped(hdrop) -> list[str]:
    try:
        paths = []
        for i in range(shell32.DragQueryFileW(hdrop, 0xFFFFFFFF, None, 0)):
            buffer = ctypes.create_unicode_buffer(shell32.DragQueryFileW(hdrop, i, None, 0) + 1)
            shell32.DragQueryFileW(hdrop, i, buffer, len(buffer))
            paths.append(buffer.value)
        return paths
    finally:
        shell32.DragFinish(hdrop)

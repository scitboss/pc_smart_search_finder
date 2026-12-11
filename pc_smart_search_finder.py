"""
PC SMART SEARCH & FINDER
Developed by: SHAWN CHOWDHURY
WWW.SOFTKEYBAZAR.COM | WWW.SCITBOSS.COM | WWW.CRACKYBAY.COM

Python 3.10+

Run:
    python pc_smart_search.py
"""

import os
import sys
import re
import json
import time
import stat
import fnmatch
import shutil
import hashlib
import threading
import queue
import subprocess
import webbrowser
import traceback
from datetime import datetime

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

try:
    import winreg
except Exception:
    winreg = None

try:
    import ctypes
    from ctypes import wintypes
except Exception:
    ctypes = None


# =====================================================================
APP_NAME = "PC SMART SEARCH & FINDER"
APP_VERSION = "1.3.0"
DEV_CREDIT = "DEVELOPED BY: SHAWN CHOWDHURY"
DEV_SITES = "WWW.SOFTKEYBAZAR.COM  |  WWW.SCITBOSS.COM  |  WWW.CRACKYBAY.COM"

COL_BG        = "#0d1117"
COL_PANEL     = "#161b22"
COL_PANEL_2   = "#1c2230"
COL_BORDER    = "#2a3444"
COL_ACCENT    = "#39e5a0"
COL_ACCENT_2  = "#2bc48a"
COL_TEXT      = "#e6edf3"
COL_TEXT_DIM  = "#8b949e"
COL_TEXT_MUT  = "#6e7681"
COL_BTN       = "#21262d"
COL_BTN_HOVER = "#30363d"
COL_RED       = "#f85149"
COL_BLUE      = "#58a6ff"
COL_SELECT    = "#1f6feb"

CATEGORIES = {
    "All Files": None,
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".xls", ".xlsx",
                  ".csv", ".ppt", ".pptx", ".md", ".epub"},
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tif", ".tiff",
               ".webp", ".svg", ".ico", ".heic", ".raw"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm",
               ".mpg", ".mpeg", ".m4v", ".3gp"},
    "Audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a", ".opus", ".aiff"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".iso", ".cab"},
    "Executable Files": {".exe", ".msi", ".bat", ".cmd", ".com", ".scr", ".msix"},
    "Applications": {".exe", ".msi", ".appx", ".msixbundle"},
    "System Files": {".sys", ".dll", ".drv", ".ini", ".inf", ".reg", ".ocx"},
    "Code Files": {".py", ".js", ".ts", ".java", ".c", ".cpp", ".cs", ".php", ".rb",
                   ".go", ".rs", ".html", ".htm", ".css", ".scss", ".json", ".xml",
                   ".yml", ".yaml", ".sh", ".ps1", ".sql"},
    "Other Files": "OTHER",
}

TEXT_EXTS = {".txt", ".py", ".php", ".html", ".htm", ".css", ".js", ".json",
             ".xml", ".log", ".ini", ".csv", ".md", ".yml", ".yaml", ".sh",
             ".ps1", ".bat", ".cmd", ".cfg", ".conf", ".sql", ".c", ".cpp",
             ".h", ".hpp", ".java", ".cs", ".rb", ".go", ".rs", ".ts"}


# =====================================================================
def human_size(n):
    try:
        n = float(n)
    except Exception:
        return "-"
    if n < 0:
        return "-"
    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    i = 0
    while n >= 1024 and i < len(units) - 1:
        n /= 1024.0
        i += 1
    return f"{int(n)} {units[i]}" if i == 0 else f"{n:.1f} {units[i]}"


def parse_size(text):
    if text is None:
        return None
    s = str(text).strip().lower()
    if not s:
        return None
    m = re.match(r"^([0-9]*\.?[0-9]+)\s*([kmgtp]?)(i?b)?$", s)
    if not m:
        return None
    mult = {"": 1, "k": 1024, "m": 1024**2, "g": 1024**3, "t": 1024**4, "p": 1024**5}[m.group(2)]
    return int(float(m.group(1)) * mult)


def format_time(ts):
    try:
        return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return "-"


def open_path(path):
    try:
        if sys.platform.startswith("win"):
            os.startfile(path)  # type: ignore
        else:
            webbrowser.open(path)
        return True
    except Exception as e:
        messagebox.showerror("Open Error", f"Could not open:\n{path}\n\n{e}")
        return False


def open_folder_select(path):
    try:
        if sys.platform.startswith("win"):
            subprocess.Popen(["explorer", "/select,", os.path.normpath(path)])
        else:
            open_path(os.path.dirname(path))
        return True
    except Exception as e:
        messagebox.showerror("Open Location", f"Could not open location:\n{e}")
        return False


# =====================================================================
class DriveManager:
    @staticmethod
    def list_drives():
        drives = []
        try:
            if ctypes is not None and sys.platform.startswith("win"):
                buf = ctypes.create_unicode_buffer(512)
                size = ctypes.windll.kernel32.GetLogicalDriveStringsW(512, buf)
                if size:
                    for d in buf[:size].split("\x00"):
                        if d.strip():
                            drives.append(d.rstrip("\\"))
        except Exception:
            pass
        if not drives:
            for c in "CDEFGHIJKLMNOPQRSTUVWXYZ":
                p = f"{c}:\\"
                if os.path.exists(p):
                    drives.append(f"{c}:")
        return drives

    @staticmethod
    def drive_info(root):
        info = {"letter": root, "label": "", "total": 0, "used": 0,
                "free": 0, "fs": "", "ok": False}
        try:
            total, used, free = shutil.disk_usage(root)
            info.update(total=total, used=used, free=free, ok=True)
        except Exception:
            pass
        if sys.platform.startswith("win") and ctypes is not None:
            try:
                vol = ctypes.create_unicode_buffer(261)
                fs = ctypes.create_unicode_buffer(261)
                serial = wintypes.DWORD()
                maxlen = wintypes.DWORD()
                flags = wintypes.DWORD()
                ok = ctypes.windll.kernel32.GetVolumeInformationW(
                    ctypes.c_wchar_p(root + "\\"),
                    vol, 261, ctypes.byref(serial), ctypes.byref(maxlen),
                    ctypes.byref(flags), fs, 261)
                if ok:
                    info["label"] = vol.value
                    info["fs"] = fs.value
            except Exception:
                pass
        return info


# =====================================================================
class SettingsManager:
    DEFAULTS = {
        "theme": "dark",
        "default_location": "",
        "max_results": 5000,
        "history_enabled": True,
        "auto_index_update": True,
        "max_content_bytes": 2 * 1024 * 1024,
        "auto_index_on_start": True,
    }

    def __init__(self, file_path):
        self.file_path = file_path
        self.data = dict(self.DEFAULTS)
        self.load()

    def load(self):
        try:
            if os.path.isfile(self.file_path):
                with open(self.file_path, "r", encoding="utf-8") as f:
                    raw = json.load(f)
                if isinstance(raw, dict):
                    self.data.update(raw)
        except Exception:
            pass

    def save(self):
        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def get(self, k, default=None):
        return self.data.get(k, self.DEFAULTS.get(k, default))

    def set(self, k, v):
        self.data[k] = v
        self.save()


# =====================================================================
class FileIndexer:
    """JSON-backed, in-memory dict lookup for very fast searches."""

    def __init__(self, index_file):
        self.index_file = index_file
        self.lock = threading.Lock()
        self.entries = []
        self.last_update = 0
        self._by_name_lc = []     # list of lowercased names parallel to entries
        self.load()

    def load(self):
        try:
            if os.path.isfile(self.index_file):
                with open(self.index_file, "r", encoding="utf-8") as f:
                    raw = json.load(f)
                with self.lock:
                    self.entries = raw.get("entries", []) or []
                    self.last_update = raw.get("last_update", 0) or 0
                    self._rebuild()
        except Exception:
            with self.lock:
                self.entries = []
                self.last_update = 0
                self._by_name_lc = []

    def _rebuild(self):
        self._by_name_lc = [(e.get("n", "") or "").lower() for e in self.entries]

    def save(self):
        try:
            with self.lock:
                payload = {"last_update": self.last_update, "entries": self.entries}
            tmp = self.index_file + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False)
            try:
                os.replace(tmp, self.index_file)
            except Exception:
                shutil.move(tmp, self.index_file)
        except Exception:
            pass

    def clear(self):
        with self.lock:
            self.entries = []
            self.last_update = 0
            self._by_name_lc = []
        self.save()

    def count(self):
        with self.lock:
            return len(self.entries)

    def is_empty(self):
        return self.count() == 0

    def search(self, text_l, max_results=200, startswith_only=False):
        out = []
        if not text_l:
            return out
        with self.lock:
            names = self._by_name_lc
            entries = self.entries
            n = len(names)
            for i in range(n):
                nm = names[i]
                if startswith_only:
                    if nm.startswith(text_l):
                        out.append(entries[i])
                else:
                    if text_l in nm:
                        out.append(entries[i])
                if len(out) >= max_results:
                    break
        return out

    # ---------- Fast parallel build ----------
    def build_async(self, roots, progress_cb, done_cb, stop_event,
                    scan_root_fn=None):
        def worker():
            collected = []
            scanned = 0
            try:
                for root in roots:
                    if stop_event.is_set():
                        break
                    gen = scan_root_fn(root, stop_event) if scan_root_fn else self._walk(root, stop_event)
                    for dirpath, dirnames, filenames in gen:
                        if stop_event.is_set():
                            break
                        try:
                            st = os.stat(dirpath)
                            collected.append({"p": dirpath,
                                              "n": os.path.basename(dirpath) or dirpath,
                                              "s": 0, "m": st.st_mtime, "t": "d"})
                        except Exception:
                            pass
                        for fn in filenames:
                            if stop_event.is_set():
                                break
                            full = os.path.join(dirpath, fn)
                            try:
                                st = os.stat(full)
                                collected.append({"p": full, "n": fn,
                                                  "s": st.st_size,
                                                  "m": st.st_mtime, "t": "f"})
                            except Exception:
                                continue
                            scanned += 1
                            if scanned % 1000 == 0:
                                progress_cb(scanned, dirpath)
                with self.lock:
                    self.entries = collected
                    self.last_update = time.time()
                    self._rebuild()
                self.save()
            except Exception:
                pass
            finally:
                done_cb(scanned, stop_event.is_set())

        t = threading.Thread(target=worker, daemon=True)
        t.start()
        return t

    def build_parallel_async(self, roots, progress_cb, done_cb, stop_event):
        """Scan each root in its own thread, merge results at the end (fast for multiple drives)."""
        per_thread = {r: [] for r in roots}
        per_thread_count = {r: 0 for r in roots}
        counter_lock = threading.Lock()
        total = [0]

        def scan_one(root):
            local = []
            scanned = 0
            try:
                for dirpath, dirnames, filenames in self._walk(root, stop_event):
                    if stop_event.is_set():
                        break
                    try:
                        st = os.stat(dirpath)
                        local.append({"p": dirpath,
                                      "n": os.path.basename(dirpath) or dirpath,
                                      "s": 0, "m": st.st_mtime, "t": "d"})
                    except Exception:
                        pass
                    for fn in filenames:
                        if stop_event.is_set():
                            break
                        full = os.path.join(dirpath, fn)
                        try:
                            st = os.stat(full)
                            local.append({"p": full, "n": fn,
                                          "s": st.st_size,
                                          "m": st.st_mtime, "t": "f"})
                        except Exception:
                            continue
                        scanned += 1
                        if scanned % 1000 == 0:
                            with counter_lock:
                                total[0] += 1000
                                cnt = total[0]
                            progress_cb(cnt, dirpath)
            except Exception:
                pass
            per_thread[root] = local
            per_thread_count[root] = scanned

        def master():
            threads = []
            try:
                for root in roots:
                    if stop_event.is_set():
                        break
                    t = threading.Thread(target=scan_one, args=(root,), daemon=True)
                    t.start()
                    threads.append(t)
                for t in threads:
                    while t.is_alive():
                        t.join(timeout=0.3)
                        if stop_event.is_set():
                            break
                merged = []
                for r in roots:
                    merged.extend(per_thread.get(r, []) or [])
                with self.lock:
                    self.entries = merged
                    self.last_update = time.time()
                    self._rebuild()
                self.save()
            except Exception:
                pass
            finally:
                total_scanned = sum(per_thread_count.values())
                done_cb(total_scanned, stop_event.is_set())

        t = threading.Thread(target=master, daemon=True)
        t.start()
        return t

    def _walk(self, root, stop_event):
        stack = [root]
        visited = set()
        while stack:
            if stop_event.is_set():
                return
            d = stack.pop()
            try:
                rp = os.path.realpath(d)
                if rp in visited:
                    continue
                visited.add(rp)
            except Exception:
                continue
            try:
                dirs, files = [], []
                with os.scandir(d) as it:
                    for e in it:
                        try:
                            if e.is_dir(follow_symlinks=False):
                                dirs.append(e.name)
                            elif e.is_file(follow_symlinks=False):
                                files.append(e.name)
                        except Exception:
                            continue
                yield d, dirs, files
                for s in dirs:
                    stack.append(os.path.join(d, s))
            except (PermissionError, FileNotFoundError, OSError):
                continue


# =====================================================================
class SearchEngine:
    def __init__(self, settings, indexer, log=None):
        self.settings = settings
        self.indexer = indexer
        self.log = log or (lambda *a, **k: None)

    @staticmethod
    def _matcher(criteria):
        q = criteria.get("query", "").strip()
        exact = criteria.get("exact", False)
        wildcard = criteria.get("wildcard", False)
        case_sensitive = criteria.get("case_sensitive", False)
        multi = criteria.get("multi", True)

        pattern = None
        if q and wildcard and any(c in q for c in "*?["):
            try:
                flags = 0 if case_sensitive else re.IGNORECASE
                pattern = re.compile(fnmatch.translate(q), flags)
            except re.error:
                pattern = None

        q_cmp = q if case_sensitive else q.lower()

        def match_name(name):
            if not q:
                return True
            if pattern is not None:
                return pattern.search(name) is not None
            if exact:
                return (name == q) if case_sensitive else (name.lower() == q_cmp)
            hay = name if case_sensitive else name.lower()
            if multi:
                parts = [p for p in re.split(r"\s+", q) if p]
                return all((p if case_sensitive else p.lower()) in hay for p in parts)
            return q_cmp in hay

        return match_name

    @staticmethod
    def passes_filters(entry, criteria):
        is_dir = entry.get("t") == "d"
        name = entry.get("n", "")
        size = entry.get("s", 0) or 0
        mtime = entry.get("m", 0) or 0

        cat = criteria.get("category") or "All Files"
        if cat != "All Files":
            exts = CATEGORIES.get(cat)
            if exts == "OTHER":
                known = set()
                for v in CATEGORIES.values():
                    if isinstance(v, set):
                        known |= v
                if not is_dir and os.path.splitext(name)[1].lower() in known:
                    return False
            elif isinstance(exts, set) and not is_dir:
                if os.path.splitext(name)[1].lower() not in exts:
                    return False

        ext_filter = (criteria.get("extension") or "").strip().lower()
        if ext_filter:
            if not ext_filter.startswith("."):
                ext_filter = "." + ext_filter
            if is_dir:
                return False
            if os.path.splitext(name)[1].lower() != ext_filter:
                return False

        if not is_dir:
            mn = criteria.get("min_size")
            mx = criteria.get("max_size")
            if mn is not None and size < mn:
                return False
            if mx is not None and size > mx:
                return False

        after = criteria.get("modified_after")
        before = criteria.get("modified_before")
        if after is not None and mtime < after:
            return False
        if before is not None and mtime > before:
            return False
        return True

    def search_index(self, criteria, cancel_event=None):
        match_name = self._matcher(criteria)
        scope = (criteria.get("scope") or "").strip()
        scope_norm = os.path.normcase(os.path.normpath(scope)) if scope else ""
        max_r = int(criteria.get("max_results", 5000) or 5000)
        results = []
        with self.indexer.lock:
            entries = list(self.indexer.entries)
        for e in entries:
            if cancel_event and cancel_event.is_set():
                break
            if len(results) >= max_r:
                break
            name = e.get("n", "")
            path = e.get("p", "")
            if scope_norm:
                try:
                    if not os.path.normcase(os.path.normpath(path)).startswith(scope_norm):
                        continue
                except Exception:
                    continue
            if not match_name(name):
                continue
            if not self.passes_filters(e, criteria):
                continue
            results.append({
                "name": name, "path": path, "folder": os.path.dirname(path),
                "size": e.get("s", 0) or 0, "modified": e.get("m", 0) or 0,
                "type": "Folder" if e.get("t") == "d"
                        else (os.path.splitext(name)[1].lower().lstrip(".").upper() or "FILE"),
            })
        return results

    def search_live(self, criteria, progress_cb, batch_cb, done_cb,
                    cancel_event, pause_event):
        match_name = self._matcher(criteria)
        roots = criteria.get("roots") or []
        max_r = int(criteria.get("max_results", 5000) or 5000)
        include_dirs = criteria.get("include_dirs", True)
        include_files = criteria.get("include_files", True)
        include_hidden = criteria.get("include_hidden", False)
        only_readonly = criteria.get("readonly", False)

        def worker():
            found = 0
            scanned = 0
            batch = []
            visited = set()
            last_progress = 0.0
            try:
                for root in roots:
                    if cancel_event.is_set():
                        break
                    stack = [root]
                    while stack:
                        if cancel_event.is_set():
                            break
                        while pause_event is not None and pause_event.is_set() and not cancel_event.is_set():
                            time.sleep(0.08)
                        d = stack.pop()
                        try:
                            rp = os.path.realpath(d)
                            if rp in visited:
                                continue
                            visited.add(rp)
                        except Exception:
                            pass
                        try:
                            with os.scandir(d) as it:
                                for e in it:
                                    if cancel_event.is_set():
                                        break
                                    try:
                                        is_dir = e.is_dir(follow_symlinks=False)
                                        is_file = e.is_file(follow_symlinks=False)
                                    except Exception:
                                        continue
                                    name = e.name
                                    full = e.path
                                    scanned += 1
                                    if is_dir:
                                        stack.append(full)
                                        if not include_dirs:
                                            continue
                                    elif not include_files:
                                        continue
                                    if not match_name(name):
                                        continue
                                    try:
                                        st = e.stat(follow_symlinks=False)
                                    except Exception:
                                        continue
                                    size = st.st_size if is_file else 0
                                    mtime = st.st_mtime
                                    entry = {"p": full, "n": name, "s": size,
                                             "m": mtime, "t": "d" if is_dir else "f"}
                                    if not self.passes_filters(entry, criteria):
                                        continue
                                    if not include_hidden:
                                        try:
                                            attrs = getattr(st, "st_file_attributes", 0)
                                            if attrs & 0x2:
                                                continue
                                            if name.startswith("."):
                                                continue
                                        except Exception:
                                            pass
                                    if only_readonly:
                                        if (st.st_mode & stat.S_IWRITE) != 0:
                                            continue
                                    batch.append({
                                        "name": name, "path": full, "folder": d,
                                        "size": size, "modified": mtime,
                                        "type": "Folder" if is_dir
                                                else (os.path.splitext(name)[1].lower().lstrip(".").upper() or "FILE"),
                                    })
                                    found += 1
                                    if len(batch) >= 80:
                                        batch_cb(batch)
                                        batch = []
                                        progress_cb(found, scanned, d)
                                    if found >= max_r:
                                        cancel_event.set()
                                        break
                                    now = time.time()
                                    if now - last_progress > 0.2:
                                        progress_cb(found, scanned, d)
                                        last_progress = now
                        except (PermissionError, FileNotFoundError, OSError):
                            continue
                        except Exception:
                            continue
                        if cancel_event.is_set():
                            break
            finally:
                if batch:
                    batch_cb(batch)
                done_cb(found, scanned, cancel_event.is_set())

        t = threading.Thread(target=worker, daemon=True)
        t.start()
        return t


# =====================================================================
class SoftwareFinder:
    @staticmethod
    def find_all():
        items = []
        if winreg is None:
            return items
        roots = {"HKLM": winreg.HKEY_LOCAL_MACHINE, "HKCU": winreg.HKEY_CURRENT_USER}
        subs = [
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
            r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall",
        ]
        for hive, root in roots.items():
            for sub in subs:
                try:
                    with winreg.OpenKey(root, sub) as k:
                        i = 0
                        while True:
                            try:
                                nk = winreg.EnumKey(k, i)
                            except OSError:
                                break
                            i += 1
                            try:
                                with winreg.OpenKey(k, nk) as sk:
                                    def getv(vname):
                                        try:
                                            return winreg.QueryValueEx(sk, vname)[0]
                                        except Exception:
                                            return ""
                                    name = getv("DisplayName")
                                    if not name:
                                        continue
                                    items.append({
                                        "name": name,
                                        "publisher": getv("Publisher"),
                                        "version": getv("DisplayVersion"),
                                        "location": getv("InstallLocation"),
                                        "uninstall": getv("UninstallString"),
                                    })
                            except Exception:
                                continue
                except Exception:
                    continue
        seen = set()
        out = []
        for it in items:
            key = (it["name"].lower(), it["version"])
            if key in seen:
                continue
            seen.add(key)
            out.append(it)
        out.sort(key=lambda x: x["name"].lower())
        return out


# =====================================================================
class ContentSearcher:
    @staticmethod
    def search(files, needle, case_sensitive, max_bytes):
        results = []
        if not needle:
            return results
        needle_c = needle if case_sensitive else needle.lower()
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if ext not in TEXT_EXTS:
                continue
            try:
                if os.path.getsize(f) > max_bytes:
                    continue
                with open(f, "rb") as fh:
                    raw = fh.read(max_bytes)
                text = raw.decode("utf-8", errors="ignore")
                hay = text if case_sensitive else text.lower()
                idx = hay.find(needle_c)
                if idx >= 0:
                    start = max(0, idx - 60)
                    end = min(len(text), idx + 120)
                    snippet = text[start:end].replace("\n", " ").replace("\r", " ")
                    results.append({"file": f, "snippet": snippet.strip()})
            except Exception:
                continue
        return results


# =====================================================================
class DuplicateFinder:
    @staticmethod
    def find(files, size_bucket_min=1, cancel_event=None):
        buckets = {}
        for f in files:
            if cancel_event and cancel_event.is_set():
                break
            try:
                sz = os.path.getsize(f)
            except Exception:
                continue
            if sz < size_bucket_min:
                continue
            buckets.setdefault(sz, []).append(f)
        groups = []
        for sz, arr in buckets.items():
            if len(arr) < 2:
                continue
            hashed = {}
            for f in arr:
                if cancel_event and cancel_event.is_set():
                    break
                try:
                    h = hashlib.sha256()
                    with open(f, "rb") as fh:
                        for chunk in iter(lambda: fh.read(1 << 20), b""):
                            h.update(chunk)
                    hashed.setdefault(h.hexdigest(), []).append(f)
                except Exception:
                    continue
            for digest, group in hashed.items():
                if len(group) > 1:
                    groups.append({"size": sz, "files": sorted(group), "hash": digest})
        groups.sort(key=lambda g: g["size"], reverse=True)
        return groups


# =====================================================================
class ThemeManager:
    def __init__(self, root):
        self.root = root
        self.style = ttk.Style()
        self.apply("dark")

    def apply(self, mode):
        if mode == "light":
            bg, fg, panel, border, btn = "#f3f4f6", "#111827", "#ffffff", "#d1d5db", "#e5e7eb"
        else:
            bg, fg, panel, border, btn = COL_BG, COL_TEXT, COL_PANEL, COL_BORDER, COL_BTN

        self.style.theme_use("clam")
        self.style.configure(".", background=bg, foreground=fg,
                             fieldbackground=panel, bordercolor=border)
        self.style.configure("TFrame", background=bg)
        self.style.configure("TLabel", background=bg, foreground=fg)
        self.style.configure("TButton", background=btn, foreground=fg, padding=5)
        self.style.map("TButton", background=[("active", COL_BTN_HOVER)],
                       foreground=[("active", COL_ACCENT)])
        self.style.configure("Accent.TButton", background=COL_ACCENT,
                             foreground="#062018", padding=5)
        self.style.configure("TEntry", fieldbackground=panel, foreground=fg,
                             insertcolor=fg, bordercolor=border)
        self.style.configure("TCombobox", fieldbackground=panel,
                             background=btn, foreground=fg)
        self.style.configure("Treeview", background=panel, fieldbackground=panel,
                             foreground=fg, rowheight=25, bordercolor=border, borderwidth=0)
        self.style.configure("Treeview.Heading", background="#0f1620",
                             foreground=COL_ACCENT, borderwidth=0, padding=5)
        self.style.map("Treeview", background=[("selected", COL_SELECT)],
                       foreground=[("selected", "#ffffff")])
        self.style.configure("TCheckbutton", background=bg, foreground=fg)
        self.style.configure("Vertical.TScrollbar", background=btn,
                             troughcolor=panel, arrowcolor=fg, bordercolor=panel)
        self.style.configure("TNotebook", background=bg, borderwidth=0)
        self.style.configure("TNotebook.Tab", background=panel, foreground=fg, padding=(12, 5))
        self.style.map("TNotebook.Tab",
                       background=[("selected", COL_PANEL_2)],
                       foreground=[("selected", COL_ACCENT)])


# =====================================================================
class MainApplication:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("1180x720")
        self.root.minsize(1000, 620)
        self.root.configure(bg=COL_BG)

        self.app_dir = self._app_dir()
        self.settings = SettingsManager(os.path.join(self.app_dir, "pc_search_settings.json"))
        self.indexer = FileIndexer(os.path.join(self.app_dir, "pc_search_index.json"))
        self.theme = ThemeManager(root)
        self.theme.apply(self.settings.get("theme", "dark"))

        self.drive_mgr = DriveManager()
        self.drives = self.drive_mgr.list_drives()
        self.search_engine = SearchEngine(self.settings, self.indexer, log=self.log)

        # ---- Thread-safe UI update queue ----
        self.ui_queue = queue.Queue()
        self.search_queue = queue.Queue()
        self.cancel_event = threading.Event()
        self.pause_event = threading.Event()
        self.is_searching = False

        self.scope_folders = []
        self.scope_drives = []

        self.results_data = []
        self.results_by_iid = {}

        self.history = self._load_history()
        self.software_cache = None

        self.suggest_popup = None
        self.suggest_listbox = None
        self.suggest_items = []
        self._suppress_suggest = False
        self._sort_state = {}

        self._instant_timer = None

        self._build_ui()
        self._bind_shortcuts()
        self._refresh_drives_async()
        self._update_dashboard()

        # Start UI pump
        self._pump_ui_queue()

        # Auto-start background index
        if self.settings.get("auto_index_on_start", True):
            self.root.after(700, self._auto_build_index)
        else:
            self.root.after(400, self._auto_load_software_silent)

    def _app_dir(self):
        if getattr(sys, "frozen", False):
            return os.path.dirname(sys.executable)
        return os.path.dirname(os.path.abspath(__file__))

    # ---------------- Thread-safe UI queue ----------------
    def post(self, fn, *args, **kwargs):
        """Call fn(*args) on the main thread from any thread."""
        self.ui_queue.put((fn, args, kwargs))

    def _pump_ui_queue(self):
        try:
            while True:
                fn, args, kwargs = self.ui_queue.get_nowait()
                try:
                    fn(*args, **kwargs)
                except Exception as e:
                    traceback.print_exc()
        except queue.Empty:
            pass
        try:
            self.root.after(40, self._pump_ui_queue)
        except Exception:
            pass

    def log(self, msg):
        self.post(self._set_status, msg)

    def _set_status(self, msg):
        if hasattr(self, "status_var"):
            try:
                self.status_var.set(msg)
            except Exception:
                pass

    # -----------------------------------------------------------------
    # UI BUILD
    # -----------------------------------------------------------------
    def _build_ui(self):
        header = tk.Frame(self.root, bg=COL_BG, height=56)
        header.pack(side="top", fill="x", padx=12, pady=(8, 2))
        header.pack_propagate(False)

        tw = tk.Frame(header, bg=COL_BG)
        tw.pack(side="left", fill="y")
        c = tk.Canvas(tw, width=34, height=34, bg=COL_BG, highlightthickness=0)
        c.pack(side="left", pady=4)
        self._draw_bolt(c, 17, 17)
        tk.Label(tw, text="PC SMART SEARCH & FINDER", bg=COL_BG, fg=COL_ACCENT,
                 font=("Segoe UI Semibold", 15, "bold")).pack(side="left", padx=(6, 0))

        right = tk.Frame(header, bg=COL_BG)
        right.pack(side="right", fill="y")
        self._flat_button(right, "ℹ About", self._show_about).pack(side="right", padx=(4, 0), pady=10)
        self._flat_button(right, "⚙ Settings", self._open_settings).pack(side="right", padx=(4, 0), pady=10)
        self.theme_btn = self._flat_button(right, self._theme_label(), self._toggle_theme)
        self.theme_btn.pack(side="right", padx=(4, 0), pady=10)

        tk.Frame(self.root, bg=COL_ACCENT, height=2).pack(side="top", fill="x", padx=12)

        body = tk.Frame(self.root, bg=COL_BG)
        body.pack(side="top", fill="both", expand=True, padx=12, pady=6)

        sidebar = tk.Frame(body, bg=COL_PANEL, width=195)
        sidebar.pack(side="left", fill="y", padx=(0, 8))
        sidebar.pack_propagate(False)
        self._build_sidebar(sidebar)

        content = tk.Frame(body, bg=COL_BG)
        content.pack(side="left", fill="both", expand=True)

        self._build_search_card(content)
        self._build_notebook(content)

        footer = tk.Frame(self.root, bg=COL_PANEL, height=28)
        footer.pack(side="bottom", fill="x")
        footer.pack_propagate(False)
        self.status_var = tk.StringVar(value="Ready.")
        tk.Label(footer, textvariable=self.status_var, bg=COL_PANEL, fg=COL_TEXT_DIM,
                 font=("Segoe UI", 9), anchor="w").pack(side="left", padx=10, fill="x", expand=True)
        tk.Label(footer, text=DEV_CREDIT, bg=COL_PANEL, fg=COL_ACCENT,
                 font=("Segoe UI", 8, "bold")).pack(side="right", padx=(0, 10))
        tk.Label(footer, text=DEV_SITES, bg=COL_PANEL, fg=COL_TEXT_MUT,
                 font=("Segoe UI", 8)).pack(side="right", padx=(0, 10))

    def _theme_label(self):
        return "☀ Light" if self.settings.get("theme") == "dark" else "🌙 Dark"

    def _draw_bolt(self, canvas, cx, cy):
        canvas.delete("all")
        canvas.create_polygon(
            cx + 2, cy - 14,
            cx - 6, cy + 2,
            cx - 1, cy + 2,
            cx - 3, cy + 14,
            cx + 6, cy - 2,
            cx + 1, cy - 2,
            fill=COL_ACCENT, outline="")

    def _flat_button(self, parent, text, command, accent=False):
        bg = COL_ACCENT if accent else COL_BTN
        fg = "#062018" if accent else COL_TEXT
        return tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                         activebackground=COL_ACCENT_2 if accent else COL_BTN_HOVER,
                         activeforeground=fg, relief="flat", bd=0,
                         font=("Segoe UI", 9, "bold"), padx=10, pady=5,
                         cursor="hand2", highlightthickness=0)

    def _build_sidebar(self, parent):
        head = tk.Frame(parent, bg=COL_PANEL)
        head.pack(fill="x", padx=10, pady=(10, 2))
        tk.Label(head, text="DASHBOARD", bg=COL_PANEL, fg=COL_ACCENT,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")

        stats = tk.Frame(parent, bg=COL_PANEL)
        stats.pack(fill="x", padx=10, pady=(2, 6))
        self.stat_labels = {}
        for key, label in [("indexed", "Indexed"), ("drives", "Drives"),
                           ("results", "Results"), ("scan_time", "Duration"),
                           ("last_scan", "Last scan"), ("status", "Status")]:
            row = tk.Frame(stats, bg=COL_PANEL)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=label + ":", bg=COL_PANEL, fg=COL_TEXT_DIM,
                     font=("Segoe UI", 9)).pack(side="left")
            v = tk.Label(row, text="-", bg=COL_PANEL, fg=COL_TEXT,
                         font=("Segoe UI", 9, "bold"))
            v.pack(side="right")
            self.stat_labels[key] = v

        tk.Frame(parent, bg=COL_BORDER, height=1).pack(fill="x", padx=10, pady=6)

        tk.Label(parent, text="QUICK ACTIONS", bg=COL_PANEL, fg=COL_ACCENT,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=10)

        for text, cmd in [
            ("🗂  Build / Update Index", self._on_build_index),
            ("🧹  Clear Index", self._on_clear_index),
            ("🌐  Search All Drives", self._use_all_drives),
            ("📁  Select Folder…", self._browse_folder),
            ("🖥  Select Drives…", self._select_drives_dialog),
            ("🗑  Clear History", self._clear_history),
        ]:
            self._flat_button(parent, text, cmd).pack(fill="x", padx=10, pady=2)

        tk.Frame(parent, bg=COL_PANEL).pack(fill="both", expand=True)

        self.index_info_lbl = tk.Label(parent, text="", bg=COL_PANEL, fg=COL_TEXT_MUT,
                                       justify="left", font=("Segoe UI", 8),
                                       wraplength=175)
        self.index_info_lbl.pack(anchor="w", padx=10, pady=(0, 4))

        self.sidebar_progress = ttk.Progressbar(parent, mode="indeterminate")
        self.sidebar_progress.pack(fill="x", padx=10, pady=(0, 10))

    def _build_search_card(self, parent):
        card = tk.Frame(parent, bg=COL_PANEL)
        card.pack(fill="x", pady=(0, 6))
        inner = tk.Frame(card, bg=COL_PANEL)
        inner.pack(fill="x", padx=10, pady=8)

        r1 = tk.Frame(inner, bg=COL_PANEL)
        r1.pack(fill="x")
        tk.Label(r1, text="Search for:", bg=COL_PANEL, fg=COL_TEXT,
                 font=("Segoe UI", 10)).pack(side="left", padx=(0, 6))
        self.query_var = tk.StringVar()
        self.search_entry = tk.Entry(r1, textvariable=self.query_var, bg="#0b0f14",
                                     fg=COL_TEXT, insertbackground=COL_ACCENT, relief="flat",
                                     bd=0, font=("Segoe UI", 11), highlightthickness=1,
                                     highlightbackground=COL_BORDER, highlightcolor=COL_ACCENT)
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 6))
        self.search_btn = self._flat_button(r1, "🔍  Search", self._on_search, accent=True)
        self.search_btn.pack(side="left", padx=(0, 4))
        self.cancel_btn = self._flat_button(r1, "✖ Cancel", self._on_cancel)
        self.cancel_btn.pack(side="left")

        self.search_entry.bind("<KeyRelease>", self._on_query_key)
        self.search_entry.bind("<Down>", self._suggest_down)
        self.search_entry.bind("<Up>", self._suggest_up)
        self.search_entry.bind("<Return>", self._on_enter)
        self.search_entry.bind("<Escape>", self._hide_suggest)
        self.search_entry.bind("<FocusOut>", lambda e: self.root.after(150, self._hide_suggest))

        r2 = tk.Frame(inner, bg=COL_PANEL)
        r2.pack(fill="x", pady=(8, 0))
        tk.Label(r2, text="Scope:", bg=COL_PANEL, fg=COL_TEXT,
                 font=("Segoe UI", 10)).pack(side="left", padx=(0, 6))
        self.scope_var = tk.StringVar(value="All Drives")
        self.scope_entry = tk.Entry(r2, textvariable=self.scope_var, bg="#0b0f14",
                                    fg=COL_TEXT, insertbackground=COL_ACCENT, relief="flat",
                                    bd=0, font=("Segoe UI", 10), highlightthickness=1,
                                    highlightbackground=COL_BORDER, highlightcolor=COL_ACCENT)
        self.scope_entry.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 6))
        self._flat_button(r2, "📁 Browse", self._browse_folder).pack(side="left", padx=(0, 4))
        self._flat_button(r2, "⚡ Build Index", self._on_build_index, accent=True).pack(side="left")

        r3 = tk.Frame(inner, bg=COL_PANEL)
        r3.pack(fill="x", pady=(8, 0))
        self.include_sub_var = tk.BooleanVar(value=True)
        self.exact_var = tk.BooleanVar(value=False)
        self.wildcard_var = tk.BooleanVar(value=False)
        self.hidden_var = tk.BooleanVar(value=False)
        self.include_dirs_var = tk.BooleanVar(value=True)
        for text, var in [("Include subfolders", self.include_sub_var),
                          ("Exact name", self.exact_var),
                          ("Wildcards", self.wildcard_var),
                          ("Include hidden", self.hidden_var),
                          ("Folders too", self.include_dirs_var)]:
            tk.Checkbutton(r3, text=text, variable=var, bg=COL_PANEL, fg=COL_TEXT,
                           selectcolor="#0b0f14", activebackground=COL_PANEL,
                           activeforeground=COL_ACCENT, font=("Segoe UI", 9),
                           bd=0, highlightthickness=0).pack(side="left", padx=(0, 12))

        right = tk.Frame(r3, bg=COL_PANEL)
        right.pack(side="right")
        tk.Label(right, text="File type:", bg=COL_PANEL, fg=COL_TEXT_DIM,
                 font=("Segoe UI", 9)).pack(side="left", padx=(0, 6))
        self.category_var = tk.StringVar(value="All Files")
        ttk.Combobox(right, textvariable=self.category_var, values=list(CATEGORIES.keys()),
                     state="readonly", width=16).pack(side="left")

    def _build_notebook(self, parent):
        nb = ttk.Notebook(parent)
        nb.pack(fill="both", expand=True)
        self.notebook = nb

        f = tk.Frame(nb, bg=COL_BG); nb.add(f, text="  📁 Files  ")
        self._build_files_tab(f)
        f = tk.Frame(nb, bg=COL_BG); nb.add(f, text="  🧩 Software  ")
        self._build_software_tab(f)
        f = tk.Frame(nb, bg=COL_BG); nb.add(f, text="  🔎 Content  ")
        self._build_content_tab(f)
        f = tk.Frame(nb, bg=COL_BG); nb.add(f, text="  🧬 Duplicates  ")
        self._build_duplicates_tab(f)
        f = tk.Frame(nb, bg=COL_BG); nb.add(f, text="  📦 Large Files  ")
        self._build_large_tab(f)
        f = tk.Frame(nb, bg=COL_BG); nb.add(f, text="  🕓 Recent  ")
        self._build_recent_tab(f)
        f = tk.Frame(nb, bg=COL_BG); nb.add(f, text="  💽 Drives  ")
        self._build_drives_tab(f)
        f = tk.Frame(nb, bg=COL_BG); nb.add(f, text="  🕘 History  ")
        self._build_history_tab(f)

    # -----------------------------------------------------------------
    # FILES TAB
    # -----------------------------------------------------------------
    def _build_files_tab(self, parent):
        flt = tk.Frame(parent, bg=COL_BG)
        flt.pack(fill="x", pady=(6, 4))
        tk.Label(flt, text="Ext:", bg=COL_BG, fg=COL_TEXT_DIM, font=("Segoe UI", 9)).pack(side="left")
        self.ext_filter_var = tk.StringVar()
        tk.Entry(flt, textvariable=self.ext_filter_var, width=8, bg=COL_PANEL, fg=COL_TEXT,
                 relief="flat", insertbackground=COL_ACCENT, highlightthickness=1,
                 highlightbackground=COL_BORDER).pack(side="left", padx=(2, 8))
        tk.Label(flt, text="Min:", bg=COL_BG, fg=COL_TEXT_DIM, font=("Segoe UI", 9)).pack(side="left")
        self.min_size_var = tk.StringVar()
        tk.Entry(flt, textvariable=self.min_size_var, width=8, bg=COL_PANEL, fg=COL_TEXT,
                 relief="flat", insertbackground=COL_ACCENT, highlightthickness=1,
                 highlightbackground=COL_BORDER).pack(side="left", padx=(2, 8))
        tk.Label(flt, text="Max:", bg=COL_BG, fg=COL_TEXT_DIM, font=("Segoe UI", 9)).pack(side="left")
        self.max_size_var = tk.StringVar()
        tk.Entry(flt, textvariable=self.max_size_var, width=8, bg=COL_PANEL, fg=COL_TEXT,
                 relief="flat", insertbackground=COL_ACCENT, highlightthickness=1,
                 highlightbackground=COL_BORDER).pack(side="left", padx=(2, 8))
        tk.Label(flt, text="Days:", bg=COL_BG, fg=COL_TEXT_DIM, font=("Segoe UI", 9)).pack(side="left")
        self.days_filter_var = tk.StringVar()
        tk.Entry(flt, textvariable=self.days_filter_var, width=5, bg=COL_PANEL, fg=COL_TEXT,
                 relief="flat", insertbackground=COL_ACCENT, highlightthickness=1,
                 highlightbackground=COL_BORDER).pack(side="left", padx=(2, 8))
        self._flat_button(flt, "Apply", self._apply_filters).pack(side="left", padx=2)
        self._flat_button(flt, "Export TXT", self._export_txt).pack(side="right", padx=2)
        self._flat_button(flt, "Export CSV", self._export_csv).pack(side="right", padx=2)

        wrap = tk.Frame(parent, bg=COL_BG)
        wrap.pack(fill="both", expand=True)
        cols = ("name", "folder", "size", "modified", "type")
        self.tree = ttk.Treeview(wrap, columns=cols, show="headings", selectmode="extended")
        for c, t, w in [("name", "File Name", 260), ("folder", "Folder", 280),
                        ("size", "Size", 80), ("modified", "Modified", 150),
                        ("type", "Type", 80)]:
            self.tree.heading(c, text=t, command=lambda cc=c: self._sort_tree(cc))
            self.tree.column(c, width=w, anchor="w", stretch=True)
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        wrap.rowconfigure(0, weight=1); wrap.columnconfigure(0, weight=1)
        self.tree.bind("<Double-1>", self._on_tree_double)
        self.tree.bind("<Button-3>", self._on_tree_right)
        self.tree.tag_configure("folder", foreground=COL_ACCENT)
        self.tree.tag_configure("file", foreground=COL_TEXT)
        self._build_context_menu()
        self.row_count_var = tk.StringVar(value="0 results")
        tk.Label(parent, textvariable=self.row_count_var, bg=COL_BG, fg=COL_TEXT_MUT,
                 font=("Segoe UI", 9), anchor="w").pack(fill="x")

    def _build_context_menu(self):
        self.ctx = tk.Menu(self.root, tearoff=0, bg=COL_PANEL, fg=COL_TEXT,
                           activebackground=COL_SELECT, activeforeground="#ffffff")
        self.ctx.add_command(label="Open", command=self._ctx_open)
        self.ctx.add_command(label="Open File Location", command=self._ctx_location)
        self.ctx.add_separator()
        self.ctx.add_command(label="Copy Path", command=self._ctx_copy_path)
        self.ctx.add_command(label="Copy Name", command=self._ctx_copy_name)
        self.ctx.add_separator()
        self.ctx.add_command(label="Properties", command=self._ctx_properties)
        self.ctx.add_command(label="Refresh", command=self._apply_filters)

    # -----------------------------------------------------------------
    # SOFTWARE
    # -----------------------------------------------------------------
    def _build_software_tab(self, parent):
        top = tk.Frame(parent, bg=COL_BG)
        top.pack(fill="x", pady=6)
        tk.Label(top, text="Filter:", bg=COL_BG, fg=COL_TEXT_DIM, font=("Segoe UI", 9)).pack(side="left")
        self.sw_filter_var = tk.StringVar()
        e = tk.Entry(top, textvariable=self.sw_filter_var, bg=COL_PANEL, fg=COL_TEXT,
                     relief="flat", insertbackground=COL_ACCENT, highlightthickness=1,
                     highlightbackground=COL_BORDER)
        e.pack(side="left", fill="x", expand=True, padx=(4, 6), ipady=4)
        e.bind("<KeyRelease>", lambda ev: self._render_software())
        self._flat_button(top, "⟳ Load Installed Software", self._load_software,
                          accent=True).pack(side="left")

        wrap = tk.Frame(parent, bg=COL_BG)
        wrap.pack(fill="both", expand=True)
        cols = ("name", "publisher", "version", "location")
        self.sw_tree = ttk.Treeview(wrap, columns=cols, show="headings", selectmode="browse")
        for c, t, w in [("name", "Software Name", 280),
                        ("publisher", "Publisher", 200),
                        ("version", "Version", 110),
                        ("location", "Install Location", 380)]:
            self.sw_tree.heading(c, text=t)
            self.sw_tree.column(c, width=w, anchor="w")
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=self.sw_tree.yview)
        self.sw_tree.configure(yscrollcommand=vsb.set)
        self.sw_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        wrap.rowconfigure(0, weight=1); wrap.columnconfigure(0, weight=1)
        self.sw_tree.bind("<Double-1>", self._open_software_location)
        self.sw_status = tk.StringVar(value="Click 'Load Installed Software' to begin.")
        tk.Label(parent, textvariable=self.sw_status, bg=COL_BG, fg=COL_TEXT_MUT,
                 font=("Segoe UI", 9)).pack(fill="x", pady=(4, 0))

    # -----------------------------------------------------------------
    # CONTENT
    # -----------------------------------------------------------------
    def _build_content_tab(self, parent):
        top = tk.Frame(parent, bg=COL_BG)
        top.pack(fill="x", pady=6)
        tk.Label(top, text="Search inside text files (from current results)",
                 bg=COL_BG, fg=COL_TEXT_DIM, font=("Segoe UI", 9)).pack(side="left")
        self.content_case_var = tk.BooleanVar(value=False)
        tk.Checkbutton(top, text="Case sensitive", variable=self.content_case_var,
                       bg=COL_BG, fg=COL_TEXT, selectcolor=COL_PANEL,
                       activebackground=COL_BG, activeforeground=COL_ACCENT,
                       font=("Segoe UI", 9)).pack(side="left", padx=6)

        bar = tk.Frame(parent, bg=COL_BG)
        bar.pack(fill="x", pady=(0, 6))
        self.content_var = tk.StringVar()
        tk.Entry(bar, textvariable=self.content_var, bg=COL_PANEL, fg=COL_TEXT,
                 relief="flat", insertbackground=COL_ACCENT, highlightthickness=1,
                 highlightbackground=COL_BORDER).pack(side="left", fill="x",
                                                      expand=True, ipady=4, padx=(0, 6))
        self._flat_button(bar, "🔎 Search Content", self._on_content_search,
                          accent=True).pack(side="left")

        wrap = tk.Frame(parent, bg=COL_BG)
        wrap.pack(fill="both", expand=True)
        self.content_tree = ttk.Treeview(wrap, columns=("file", "snippet"), show="headings")
        self.content_tree.heading("file", text="File")
        self.content_tree.column("file", width=320, anchor="w")
        self.content_tree.heading("snippet", text="Match snippet")
        self.content_tree.column("snippet", width=560, anchor="w")
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=self.content_tree.yview)
        self.content_tree.configure(yscrollcommand=vsb.set)
        self.content_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        wrap.rowconfigure(0, weight=1); wrap.columnconfigure(0, weight=1)
        self.content_tree.bind("<Double-1>", self._open_content_location)

    # -----------------------------------------------------------------
    # DUPLICATES
    # -----------------------------------------------------------------
    def _build_duplicates_tab(self, parent):
        top = tk.Frame(parent, bg=COL_BG)
        top.pack(fill="x", pady=6)
        self.dup_status = tk.StringVar(value="Uses current file search results.")
        tk.Label(top, textvariable=self.dup_status, bg=COL_BG, fg=COL_TEXT_DIM,
                 font=("Segoe UI", 9)).pack(side="left")
        self._flat_button(top, "Export", self._export_duplicates).pack(side="right", padx=4)
        self._flat_button(top, "🧬 Find Duplicates", self._on_find_duplicates,
                          accent=True).pack(side="right")

        wrap = tk.Frame(parent, bg=COL_BG)
        wrap.pack(fill="both", expand=True)
        self.dup_tree = ttk.Treeview(wrap, columns=("g", "size", "file"), show="headings")
        self.dup_tree.heading("g", text="#")
        self.dup_tree.column("g", width=50, anchor="center")
        self.dup_tree.heading("size", text="Size")
        self.dup_tree.column("size", width=90, anchor="e")
        self.dup_tree.heading("file", text="File path")
        self.dup_tree.column("file", width=740, anchor="w")
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=self.dup_tree.yview)
        self.dup_tree.configure(yscrollcommand=vsb.set)
        self.dup_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        wrap.rowconfigure(0, weight=1); wrap.columnconfigure(0, weight=1)
        self.dup_tree.bind("<Double-1>", lambda e: self._open_tree_path(self.dup_tree))
        self.dup_groups = []

    # -----------------------------------------------------------------
    # LARGE
    # -----------------------------------------------------------------
    def _build_large_tab(self, parent):
        top = tk.Frame(parent, bg=COL_BG)
        top.pack(fill="x", pady=6)
        tk.Label(top, text="Minimum size:", bg=COL_BG, fg=COL_TEXT_DIM,
                 font=("Segoe UI", 9)).pack(side="left")
        self.large_size_var = tk.StringVar(value="100 MB")
        ttk.Combobox(top, textvariable=self.large_size_var, width=12,
                     values=["100 MB", "500 MB", "1 GB", "Custom"]).pack(side="left", padx=(4, 10))
        self.large_top_var = tk.StringVar(value="100")
        tk.Label(top, text="Top N:", bg=COL_BG, fg=COL_TEXT_DIM, font=("Segoe UI", 9)).pack(side="left")
        tk.Entry(top, textvariable=self.large_top_var, width=6, bg=COL_PANEL, fg=COL_TEXT,
                 relief="flat", insertbackground=COL_ACCENT, highlightthickness=1,
                 highlightbackground=COL_BORDER).pack(side="left", padx=4)
        self._flat_button(top, "📦 Find Large Files", self._on_find_large,
                          accent=True).pack(side="right")

        wrap = tk.Frame(parent, bg=COL_BG)
        wrap.pack(fill="both", expand=True)
        self.large_tree = ttk.Treeview(wrap, columns=("name", "path", "size", "modified"),
                                       show="headings")
        for c, t, w in [("name", "File Name", 240), ("path", "Path", 580),
                        ("size", "Size", 90), ("modified", "Modified", 150)]:
            self.large_tree.heading(c, text=t)
            self.large_tree.column(c, width=w, anchor="w")
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=self.large_tree.yview)
        self.large_tree.configure(yscrollcommand=vsb.set)
        self.large_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        wrap.rowconfigure(0, weight=1); wrap.columnconfigure(0, weight=1)
        self.large_tree.bind("<Double-1>", lambda e: self._open_tree_path(self.large_tree))

    # -----------------------------------------------------------------
    # RECENT
    # -----------------------------------------------------------------
    def _build_recent_tab(self, parent):
        top = tk.Frame(parent, bg=COL_BG)
        top.pack(fill="x", pady=6)
        tk.Label(top, text="Within:", bg=COL_BG, fg=COL_TEXT_DIM, font=("Segoe UI", 9)).pack(side="left")
        self.recent_days_var = tk.StringVar(value="7 days")
        ttk.Combobox(top, textvariable=self.recent_days_var, width=12,
                     values=["24 hours", "7 days", "30 days", "90 days"]).pack(side="left", padx=(4, 10))
        self._flat_button(top, "🕓 Find Recent", self._on_find_recent,
                          accent=True).pack(side="right")

        wrap = tk.Frame(parent, bg=COL_BG)
        wrap.pack(fill="both", expand=True)
        self.recent_tree = ttk.Treeview(wrap, columns=("name", "path", "size", "modified"),
                                        show="headings")
        for c, t, w in [("name", "File Name", 240), ("path", "Path", 580),
                        ("size", "Size", 90), ("modified", "Modified", 150)]:
            self.recent_tree.heading(c, text=t)
            self.recent_tree.column(c, width=w, anchor="w")
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=self.recent_tree.yview)
        self.recent_tree.configure(yscrollcommand=vsb.set)
        self.recent_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        wrap.rowconfigure(0, weight=1); wrap.columnconfigure(0, weight=1)
        self.recent_tree.bind("<Double-1>", lambda e: self._open_tree_path(self.recent_tree))

    # -----------------------------------------------------------------
    # DRIVES
    # -----------------------------------------------------------------
    def _build_drives_tab(self, parent):
        top = tk.Frame(parent, bg=COL_BG)
        top.pack(fill="x", pady=6)
        self._flat_button(top, "Use Selected as Scope", self._use_selected_drive).pack(side="right", padx=4)
        self._flat_button(top, "⟳ Refresh Drives", self._refresh_drives_async,
                          accent=True).pack(side="right")

        wrap = tk.Frame(parent, bg=COL_BG)
        wrap.pack(fill="both", expand=True)
        cols = ("drive", "label", "fs", "total", "used", "free", "percent")
        self.drive_tree = ttk.Treeview(wrap, columns=cols, show="headings", selectmode="browse")
        for c, t, w in [("drive", "Drive", 70), ("label", "Volume Label", 180),
                        ("fs", "File System", 110), ("total", "Total", 110),
                        ("used", "Used", 110), ("free", "Free", 110),
                        ("percent", "Usage", 220)]:
            self.drive_tree.heading(c, text=t)
            self.drive_tree.column(c, width=w, anchor="w")
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=self.drive_tree.yview)
        self.drive_tree.configure(yscrollcommand=vsb.set)
        self.drive_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        wrap.rowconfigure(0, weight=1); wrap.columnconfigure(0, weight=1)
        self.drive_tree.bind("<Double-1>", self._open_drive)

    # -----------------------------------------------------------------
    # HISTORY
    # -----------------------------------------------------------------
    def _build_history_tab(self, parent):
        top = tk.Frame(parent, bg=COL_BG)
        top.pack(fill="x", pady=6)
        self._flat_button(top, "🗑 Clear History", self._clear_history).pack(side="right")
        self.history_list = tk.Listbox(parent, bg=COL_PANEL, fg=COL_TEXT,
                                       selectbackground=COL_SELECT,
                                       selectforeground="#ffffff", relief="flat", bd=0,
                                       highlightthickness=1, highlightbackground=COL_BORDER,
                                       font=("Segoe UI", 10))
        self.history_list.pack(fill="both", expand=True)
        self.history_list.bind("<Double-1>", self._use_history_entry)
        self._render_history()

    # -----------------------------------------------------------------
    # SHORTCUTS
    # -----------------------------------------------------------------
    def _bind_shortcuts(self):
        self.root.bind("<Control-f>", lambda e: (self.search_entry.focus_set(), "break")[1])
        self.root.bind("<Control-r>", lambda e: self._apply_filters())
        self.root.bind("<Control-e>", lambda e: self._export_csv())
        self.root.bind("<Control-l>", lambda e: self._browse_folder())
        self.root.bind("<F5>", lambda e: self._refresh_all())
        self.root.bind("<Escape>", self._on_escape)

    def _on_escape(self, event=None):
        if self.is_searching:
            self._on_cancel()
        self._hide_suggest()
        return "break"

    # -----------------------------------------------------------------
    # DASHBOARD
    # -----------------------------------------------------------------
    def _update_dashboard(self, duration=None):
        try:
            self.stat_labels["indexed"].config(text=str(self.indexer.count()))
            self.stat_labels["drives"].config(text=str(len(self.drives)))
            self.stat_labels["results"].config(text=str(len(self.results_data)))
            if duration is not None:
                self.stat_labels["scan_time"].config(text=f"{duration:.2f}s")
            lu = self.indexer.last_update
            self.stat_labels["last_scan"].config(text=format_time(lu) if lu else "-")
            self.stat_labels["status"].config(
                text="Searching…" if self.is_searching else "Idle",
                fg=COL_ACCENT if self.is_searching else COL_TEXT)
            if lu:
                try:
                    idx_size = os.path.getsize(self.indexer.index_file)
                except Exception:
                    idx_size = 0
                self.index_info_lbl.config(
                    text=f"Index: {self.indexer.count()} entries\n"
                         f"Size: {human_size(idx_size)}\n"
                         f"Updated: {format_time(lu)}")
            else:
                self.index_info_lbl.config(text="No index yet.\nBuilding in background…")
        except Exception:
            pass

    def _refresh_drives_async(self):
        def work():
            drives = self.drive_mgr.list_drives()
            infos = [self.drive_mgr.drive_info(d) for d in drives]
            self.post(self._apply_drives, drives, infos)
        threading.Thread(target=work, daemon=True).start()

    def _apply_drives(self, drives, infos):
        self.drives = drives
        try:
            self.drive_tree.delete(*self.drive_tree.get_children())
        except Exception:
            pass
        for info in infos:
            pct = f"{info['used']*100/info['total']:.1f}% used" if info["total"] else "-"
            self.drive_tree.insert("", "end", values=(
                info["letter"], info["label"] or "-", info["fs"] or "-",
                human_size(info["total"]) if info["ok"] else "N/A",
                human_size(info["used"]) if info["ok"] else "N/A",
                human_size(info["free"]) if info["ok"] else "N/A", pct))
        self._update_dashboard()

    # -----------------------------------------------------------------
    # AUTO BACKGROUND INDEX (parallel for speed)
    # -----------------------------------------------------------------
    def _auto_build_index(self):
        roots = [d + "\\" for d in self.drives if os.path.isdir(d + "\\")]
        if not roots:
            return
        self._set_status("Building index in background (parallel scan)…")
        try:
            self.sidebar_progress.start(10)
        except Exception:
            pass
        stop_ev = threading.Event()

        def progress(n, cur):
            self.post(self._set_status, f"Indexing… {n} items | {cur[:60]}")

        def done(n, cancelled):
            self.post(self.sidebar_progress_stop_safe)
            self.post(self._update_dashboard)
            self.post(self._set_status,
                      f"Index ready: {self.indexer.count()} entries. Search is instant now.")

        self.indexer.build_parallel_async(roots, progress, done, stop_ev)

    def sidebar_progress_stop_safe(self):
        try:
            self.sidebar_progress.stop()
        except Exception:
            pass

    # -----------------------------------------------------------------
    # INSTANT SEARCH (Everything-like)
    # -----------------------------------------------------------------
    def _schedule_instant_search(self):
        if self._instant_timer is not None:
            try:
                self.root.after_cancel(self._instant_timer)
            except Exception:
                pass
        self._instant_timer = self.root.after(50, self._run_instant_search)

    def _run_instant_search(self):
        self._instant_timer = None
        q = self.query_var.get().strip()
        if not q:
            self._reset_results()
            self._set_status("Type to search…")
            return
        if self.indexer.is_empty():
            self._set_status("No index yet — first scan running in background. Press Enter for live scan.")
            return
        crit = self._build_criteria()
        # Use fast index lookup for instant results (substring match on lowercased names)
        q_l = q.lower()
        names = self.indexer.search(q_l, max_results=int(
            self.settings.get("max_results", 5000) or 5000))
        # Convert index entries to result dicts with filters
        results = []
        match_name = SearchEngine._matcher(crit)
        scope = (crit.get("scope") or "").strip()
        scope_norm = os.path.normcase(os.path.normpath(scope)) if scope else ""
        for e in names:
            name = e.get("n", "")
            path = e.get("p", "")
            if scope_norm:
                try:
                    if not os.path.normcase(os.path.normpath(path)).startswith(scope_norm):
                        continue
                except Exception:
                    continue
            if not match_name(name):
                continue
            if not SearchEngine.passes_filters(e, crit):
                continue
            results.append({
                "name": name, "path": path, "folder": os.path.dirname(path),
                "size": e.get("s", 0) or 0, "modified": e.get("m", 0) or 0,
                "type": "Folder" if e.get("t") == "d"
                        else (os.path.splitext(name)[1].lower().lstrip(".").upper() or "FILE"),
            })
        self._reset_results()
        self._add_results_batch(results)
        self._set_status(f"{len(results)} results (indexed, instant)")

    def _on_query_key(self, event):
        if self._suppress_suggest:
            return
        if event.keysym in ("Up", "Down", "Return", "Escape", "Tab"):
            return
        text = self.query_var.get().strip()
        if len(text) < 1:
            self._hide_suggest()
            return
        self._schedule_instant_search()
        if len(text) >= 2:
            self._build_suggestions(text)
        else:
            self._hide_suggest()

    def _build_suggestions(self, text):
        tl = text.lower()
        items, seen = [], set()

        def add(v):
            if v and v not in seen:
                seen.add(v)
                items.append(v)

        if not self.indexer.is_empty():
            for e in self.indexer.search(tl, max_results=25, startswith_only=True):
                add(e.get("n"))
            if len(items) < 20:
                for e in self.indexer.search(tl, max_results=25):
                    add(e.get("n"))
                    if len(items) >= 25:
                        break

        if self.software_cache:
            for s in self.software_cache:
                nm = s.get("name")
                if nm and tl in nm.lower():
                    add(nm)
                    if len(items) >= 30:
                        break

        for h in self.history:
            if tl in h.lower():
                add(h)
                if len(items) >= 35:
                    break

        if text.startswith(".") or text.endswith("."):
            exts = set()
            for v in CATEGORIES.values():
                if isinstance(v, set):
                    exts |= v
            for e in sorted(exts):
                if e.startswith(tl):
                    add(e)
                    if len(items) >= 40:
                        break

        if items:
            self._show_suggestions(items)
        else:
            self._hide_suggest()

    def _show_suggestions(self, items):
        self._hide_suggest()
        self.suggest_items = items
        try:
            self.suggest_popup = tk.Toplevel(self.root)
            self.suggest_popup.wm_overrideredirect(True)
            x = self.search_entry.winfo_rootx()
            y = self.search_entry.winfo_rooty() + self.search_entry.winfo_height() + 2
            w = max(self.search_entry.winfo_width(), 320)
            h = min(22 * len(items) + 4, 320)
            self.suggest_popup.geometry(f"{w}x{h}+{x}+{y}")
            frame = tk.Frame(self.suggest_popup, bg=COL_PANEL_2,
                             highlightthickness=1, highlightbackground=COL_ACCENT)
            frame.pack(fill="both", expand=True)
            self.suggest_listbox = tk.Listbox(
                frame, bg=COL_PANEL_2, fg=COL_TEXT,
                selectbackground=COL_SELECT, selectforeground="#ffffff",
                relief="flat", bd=0, font=("Segoe UI", 10),
                activestyle="none", highlightthickness=0)
            self.suggest_listbox.pack(fill="both", expand=True)
            for it in items:
                self.suggest_listbox.insert("end", it)
            self.suggest_listbox.bind("<ButtonRelease-1>", self._suggest_click)
            self.suggest_listbox.bind("<Return>", self._suggest_click)
            self.suggest_listbox.selection_set(0)
        except Exception:
            self._hide_suggest()

    def _hide_suggest(self, event=None):
        try:
            if self.suggest_popup is not None:
                self.suggest_popup.destroy()
        except Exception:
            pass
        self.suggest_popup = None
        self.suggest_listbox = None
        self.suggest_items = []

    def _suggest_down(self, event):
        if self.suggest_listbox is None:
            return
        sel = self.suggest_listbox.curselection()
        idx = 0 if not sel else min(len(self.suggest_items) - 1, sel[0] + 1)
        self.suggest_listbox.selection_clear(0, "end")
        self.suggest_listbox.selection_set(idx)
        self.suggest_listbox.see(idx)
        return "break"

    def _suggest_up(self, event):
        if self.suggest_listbox is None:
            return
        sel = self.suggest_listbox.curselection()
        if not sel:
            return
        idx = max(0, sel[0] - 1)
        self.suggest_listbox.selection_clear(0, "end")
        self.suggest_listbox.selection_set(idx)
        self.suggest_listbox.see(idx)
        return "break"

    def _suggest_click(self, event=None):
        if self.suggest_listbox is None:
            return
        sel = self.suggest_listbox.curselection()
        if not sel:
            return
        value = self.suggest_items[sel[0]]
        self._suppress_suggest = True
        try:
            self.query_var.set(value)
            self.search_entry.icursor("end")
        finally:
            self._suppress_suggest = False
        self._hide_suggest()
        self._schedule_instant_search()

    def _on_enter(self, event):
        if self.suggest_listbox is not None:
            self._suggest_click()
            return "break"
        self._on_search()
        return "break"

    # -----------------------------------------------------------------
    # SEARCH ACTIONS
    # -----------------------------------------------------------------
    def _build_criteria(self):
        days = self.days_filter_var.get().strip()
        modified_after = None
        if days:
            try:
                modified_after = time.time() - float(days) * 86400
            except Exception:
                pass
        return {
            "query": self.query_var.get().strip(),
            "scope": (self.scope_var.get().strip()
                      if self.scope_var.get() not in ("All Drives", "") else ""),
            "roots": self._resolve_roots(),
            "exact": self.exact_var.get(),
            "wildcard": self.wildcard_var.get(),
            "case_sensitive": False,
            "multi": True,
            "category": self.category_var.get(),
            "extension": self.ext_filter_var.get().strip(),
            "min_size": parse_size(self.min_size_var.get()),
            "max_size": parse_size(self.max_size_var.get()),
            "modified_after": modified_after,
            "modified_before": None,
            "include_hidden": self.hidden_var.get(),
            "readonly": False,
            "include_dirs": self.include_dirs_var.get(),
            "include_files": True,
            "max_results": int(self.settings.get("max_results", 5000) or 5000),
        }

    def _resolve_roots(self):
        if self.scope_folders:
            return list(self.scope_folders)
        if self.scope_drives:
            return list(self.scope_drives)
        scope = self.scope_var.get().strip()
        if scope and scope not in ("All Drives", "") and os.path.isdir(scope):
            return [scope]
        return [d + "\\" for d in self.drives if os.path.isdir(d + "\\")]

    def _on_search(self):
        if self.is_searching:
            self._on_cancel()
            return
        self._hide_suggest()
        crit = self._build_criteria()
        if not crit["query"] and not crit["extension"] and crit["category"] == "All Files":
            self._set_status("Enter a keyword.")
            return
        self._save_history(crit["query"])
        if not self.indexer.is_empty():
            results = self.search_engine.search_index(crit, self.cancel_event)
            self._reset_results()
            self._add_results_batch(results)
            self._set_status(f"{len(results)} results (from index).")
            return
        self._start_live_search(crit)

    def _start_live_search(self, crit):
        self._reset_results()
        self.is_searching = True
        self.cancel_event.clear()
        self.pause_event.clear()
        try:
            self.search_btn.config(text="⏹ Stop", bg=COL_RED)
        except Exception:
            pass
        try:
            self.sidebar_progress.start(12)
        except Exception:
            pass
        self._set_status("Scanning filesystem…")
        start = time.time()

        def progress_cb(f, s, c):
            self.search_queue.put(("progress", (f, s, c)))

        def batch_cb(b):
            self.search_queue.put(("batch", b))

        def done_cb(f, s, cancelled):
            dur = time.time() - start
            self.search_queue.put(("done", (f, s, dur, cancelled)))

        self.search_engine.search_live(crit, progress_cb, batch_cb, done_cb,
                                       self.cancel_event, self.pause_event)
        self.root.after(60, self._poll_search_queue)

    def _poll_search_queue(self):
        try:
            while True:
                kind, data = self.search_queue.get_nowait()
                if kind == "batch":
                    self._add_results_batch(data)
                elif kind == "progress":
                    f, s, c = data
                    self._set_status(f"Scanning… {f} matches | {s} items | {c[:70]}")
                elif kind == "done":
                    f, s, dur, cancelled = data
                    self._on_search_done(None, dur, cancelled, live=True)
                    return
        except queue.Empty:
            pass
        if self.is_searching:
            self.root.after(60, self._poll_search_queue)

    def _on_search_done(self, results, duration, cancelled, live=False):
        if results is not None:
            self._add_results_batch(results)
        self.is_searching = False
        try:
            self.search_btn.config(text="🔍  Search", bg=COL_ACCENT)
        except Exception:
            pass
        try:
            self.sidebar_progress.stop()
        except Exception:
            pass
        if cancelled:
            self._set_status(f"Search stopped. {len(self.results_data)} results in {duration:.2f}s")
        else:
            self._set_status(f"Search complete. {len(self.results_data)} results in {duration:.2f}s")
        self._update_dashboard(duration)

    def _on_cancel(self):
        if self.is_searching:
            self.cancel_event.set()
            self._set_status("Stopping…")

    def _add_results_batch(self, batch):
        max_r = int(self.settings.get("max_results", 5000) or 5000)
        for r in batch:
            if len(self.results_data) >= max_r:
                break
            self.results_data.append(r)
            is_dir = r["type"] == "Folder"
            iid = self.tree.insert("", "end", values=(
                r["name"], r["folder"],
                human_size(r["size"]) if not is_dir else "-",
                format_time(r["modified"]) if r["modified"] else "-",
                r["type"]), tags=("folder" if is_dir else "file",))
            self.results_by_iid[iid] = r
        self.row_count_var.set(f"{len(self.results_data)} results")
        self.stat_labels["results"].config(text=str(len(self.results_data)))

    def _reset_results(self):
        self.results_data = []
        self.results_by_iid = {}
        try:
            self.tree.delete(*self.tree.get_children())
        except Exception:
            pass
        self.row_count_var.set("0 results")
        self.stat_labels["results"].config(text="0")

    # -----------------------------------------------------------------
    # CONTEXT MENU
    # -----------------------------------------------------------------
    def _on_tree_right(self, event):
        iid = self.tree.identify_row(event.y)
        if iid:
            if iid not in self.tree.selection():
                self.tree.selection_set(iid)
            self.ctx.post(event.x_root, event.y_root)

    def _selected_result(self):
        sel = self.tree.selection()
        return self.results_by_iid.get(sel[0]) if sel else None

    def _ctx_open(self):
        r = self._selected_result()
        if r:
            open_path(r["path"])

    def _ctx_location(self):
        r = self._selected_result()
        if r:
            open_folder_select(r["path"])

    def _ctx_copy_path(self):
        r = self._selected_result()
        if r:
            self.root.clipboard_clear()
            self.root.clipboard_append(r["path"])
            self._set_status("Path copied.")

    def _ctx_copy_name(self):
        r = self._selected_result()
        if r:
            self.root.clipboard_clear()
            self.root.clipboard_append(r["name"])
            self._set_status("Name copied.")

    def _ctx_properties(self):
        r = self._selected_result()
        if not r:
            return
        msg = (f"Name: {r['name']}\nPath: {r['path']}\n"
               f"Type: {r['type']}\nSize: {human_size(r['size'])}\n"
               f"Modified: {format_time(r['modified'])}")
        try:
            st = os.stat(r["path"])
            msg += f"\nCreated: {format_time(st.st_ctime)}"
            msg += f"\nAccessed: {format_time(st.st_atime)}"
        except Exception:
            pass
        messagebox.showinfo("Properties", msg)

    def _on_tree_double(self, event):
        r = self._selected_result()
        if not r:
            return
        if os.path.isdir(r["path"]):
            self.scope_folders = [r["path"]]
            self.scope_drives = []
            self.scope_var.set("Custom: " + r["path"])
        else:
            open_path(r["path"])

    # -----------------------------------------------------------------
    # FILTERS / SORT
    # -----------------------------------------------------------------
    def _apply_filters(self):
        if not self.results_data:
            self._set_status("No results. Run a search first.")
            return
        crit = self._build_criteria()
        match_name = SearchEngine._matcher(crit)
        filt = []
        for r in self.results_data:
            entry = {"p": r["path"], "n": r["name"], "s": r["size"],
                     "m": r["modified"], "t": "d" if r["type"] == "Folder" else "f"}
            if crit["query"] and not match_name(r["name"]):
                continue
            if not SearchEngine.passes_filters(entry, crit):
                continue
            filt.append(r)
        self._reset_results()
        self._add_results_batch(filt)
        self._set_status(f"Filters applied. {len(filt)} results remain.")

    def _sort_tree(self, col):
        items = [(self.tree.set(iid, col), iid) for iid in self.tree.get_children("")]
        rev = self._sort_state.get(col, False)
        if col == "size":
            key = lambda t: self.results_by_iid.get(t[1], {}).get("size", 0)
        elif col == "modified":
            key = lambda t: self.results_by_iid.get(t[1], {}).get("modified", 0)
        else:
            key = lambda t: t[0].lower()
        items.sort(key=key, reverse=rev)
        for i, (_, iid) in enumerate(items):
            self.tree.move(iid, "", i)
        self._sort_state[col] = not rev

    # -----------------------------------------------------------------
    # EXPORT
    # -----------------------------------------------------------------
    def _export_csv(self):
        if not self.results_data:
            self._set_status("No results to export.")
            return
        path = filedialog.asksaveasfilename(title="Export CSV", defaultextension=".csv",
                                            filetypes=[("CSV", "*.csv"), ("All", "*.*")])
        if not path:
            return
        try:
            import csv
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["Name", "Folder", "Size", "Modified", "Type", "Path"])
                for r in self.results_data:
                    w.writerow([r["name"], r["folder"], r["size"],
                                format_time(r["modified"]), r["type"], r["path"]])
            self._set_status(f"Exported {len(self.results_data)} rows.")
        except Exception as e:
            messagebox.showerror("Export CSV", str(e))

    def _export_txt(self):
        if not self.results_data:
            self._set_status("No results to export.")
            return
        path = filedialog.asksaveasfilename(title="Export TXT", defaultextension=".txt",
                                            filetypes=[("Text", "*.txt"), ("All", "*.*")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"{APP_NAME}\nExported: {datetime.now()}\n")
                f.write("=" * 100 + "\n")
                for r in self.results_data:
                    f.write(f"{r['name']}\n  {r['path']}\n  "
                            f"size={human_size(r['size'])} modified={format_time(r['modified'])} "
                            f"type={r['type']}\n")
            self._set_status(f"Exported {len(self.results_data)} rows.")
        except Exception as e:
            messagebox.showerror("Export TXT", str(e))

    # -----------------------------------------------------------------
    # SCOPE / DRIVES
    # -----------------------------------------------------------------
    def _browse_folder(self):
        d = filedialog.askdirectory(title="Select folder")
        if d:
            self.scope_folders = [d]
            self.scope_drives = []
            self.scope_var.set(d)

    def _use_all_drives(self):
        self.scope_folders = []
        self.scope_drives = []
        self.scope_var.set("All Drives")

    def _use_selected_drive(self):
        sel = self.drive_tree.selection()
        if not sel:
            self._set_status("Select a drive first.")
            return
        d = self.drive_tree.item(sel[0], "values")[0].rstrip("\\") + "\\"
        self.scope_drives = [d]
        self.scope_folders = []
        self.scope_var.set(f"Drive: {d}")

    def _select_drives_dialog(self):
        if not self.drives:
            messagebox.showinfo("Drives", "No drives detected.")
            return
        win = tk.Toplevel(self.root)
        win.title("Select Drives")
        win.configure(bg=COL_BG)
        win.geometry("320x380")
        win.transient(self.root)
        win.grab_set()
        tk.Label(win, text="Choose drives to search:", bg=COL_BG, fg=COL_TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=10, pady=(10, 4))
        vars_ = {}
        for d in self.drives:
            v = tk.BooleanVar(value=(d + "\\") in self.scope_drives)
            tk.Checkbutton(win, text=d + "\\", variable=v, bg=COL_BG, fg=COL_TEXT,
                           selectcolor=COL_PANEL, activebackground=COL_BG,
                           activeforeground=COL_ACCENT).pack(anchor="w", padx=14, pady=2)
            vars_[d] = v

        def apply_sel():
            chosen = [d + "\\" for d, v in vars_.items() if v.get()]
            self.scope_drives = chosen
            self.scope_folders = []
            self.scope_var.set("Custom: " + ", ".join(chosen) if chosen else "All Drives")
            win.destroy()

        btns = tk.Frame(win, bg=COL_BG)
        btns.pack(fill="x", padx=10, pady=10, side="bottom")
        tk.Button(btns, text="Apply", command=apply_sel, bg=COL_ACCENT, fg="#062018",
                  relief="flat", bd=0, font=("Segoe UI", 9, "bold"),
                  padx=12, pady=6).pack(side="right")
        tk.Button(btns, text="Cancel", command=win.destroy, bg=COL_BTN, fg=COL_TEXT,
                  relief="flat", bd=0, font=("Segoe UI", 9, "bold"),
                  padx=12, pady=6).pack(side="right", padx=6)

    # -----------------------------------------------------------------
    # INDEX
    # -----------------------------------------------------------------
    def _on_build_index(self):
        roots = self._resolve_roots()
        if not roots:
            messagebox.showwarning("Build Index", "No drives/folders available.")
            return
        self._set_status("Building index (parallel)…")
        try:
            self.sidebar_progress.start(10)
        except Exception:
            pass
        stop_ev = threading.Event()

        def progress(n, cur):
            self.post(self._set_status, f"Indexing… {n} files | {cur[:70]}")

        def done(n, cancelled):
            self.post(self.sidebar_progress_stop_safe)
            self.post(self._update_dashboard)
            self.post(self._set_status,
                      f"Index built: {self.indexer.count()} entries.")

        self.indexer.build_parallel_async(roots, progress, done, stop_ev)

    def _on_clear_index(self):
        if not messagebox.askyesno("Clear Index", "Delete current index?"):
            return
        self.indexer.clear()
        self._update_dashboard()
        self._set_status("Index cleared.")

    # -----------------------------------------------------------------
    # SOFTWARE
    # -----------------------------------------------------------------
    def _auto_load_software_silent(self):
        def work():
            data = SoftwareFinder.find_all()
            self.post(lambda: setattr(self, "software_cache", data))
        threading.Thread(target=work, daemon=True).start()

    def _load_software(self):
        self.sw_status.set("Loading…")
        try:
            self.sidebar_progress.start(10)
        except Exception:
            pass

        def work():
            data = SoftwareFinder.find_all()
            self.post(self._apply_software, data)
        threading.Thread(target=work, daemon=True).start()

    def _apply_software(self, data):
        try:
            self.sidebar_progress.stop()
        except Exception:
            pass
        self.software_cache = data
        self._render_software()
        self.sw_status.set(f"{len(data)} applications found.")

    def _render_software(self):
        if self.software_cache is None:
            return
        q = self.sw_filter_var.get().strip().lower()
        self.sw_tree.delete(*self.sw_tree.get_children())
        for it in self.software_cache:
            if q and q not in (it["name"] + " " + (it["publisher"] or "")).lower():
                continue
            self.sw_tree.insert("", "end", values=(
                it["name"], it["publisher"] or "-",
                it["version"] or "-", it["location"] or "-"))

    def _open_software_location(self, event=None):
        sel = self.sw_tree.selection()
        if not sel:
            return
        loc = self.sw_tree.item(sel[0], "values")[3]
        if loc and os.path.isdir(loc):
            open_path(loc)
        else:
            self._set_status("Install location unavailable.")

    # -----------------------------------------------------------------
    # CONTENT
    # -----------------------------------------------------------------
    def _on_content_search(self):
        needle = self.content_var.get().strip()
        if not needle:
            return
        files = [r["path"] for r in self.results_data if r["type"] != "Folder"]
        if not files:
            self._set_status("Run a file search first.")
            return
        self._set_status(f"Searching inside {len(files)} files…")
        case_s = self.content_case_var.get()
        max_b = int(self.settings.get("max_content_bytes", 2 * 1024 * 1024) or 0)

        def work():
            res = ContentSearcher.search(files, needle, case_s, max_b)
            self.post(self._apply_content, res)
        threading.Thread(target=work, daemon=True).start()

    def _apply_content(self, res):
        self.content_tree.delete(*self.content_tree.get_children())
        for r in res:
            self.content_tree.insert("", "end", values=(r["file"], r["snippet"]))
        self._set_status(f"{len(res)} matching files.")

    def _open_content_location(self, event=None):
        sel = self.content_tree.selection()
        if sel:
            open_folder_select(self.content_tree.item(sel[0], "values")[0])

    # -----------------------------------------------------------------
    # DUPLICATES
    # -----------------------------------------------------------------
    def _on_find_duplicates(self):
        files = [r["path"] for r in self.results_data if r["type"] != "Folder"]
        if len(files) < 2:
            self._set_status("Need ≥2 file results.")
            return
        self.dup_status.set("Hashing…")
        try:
            self.sidebar_progress.start(12)
        except Exception:
            pass

        def work():
            groups = DuplicateFinder.find(files)
            self.post(self._apply_duplicates, groups)
        threading.Thread(target=work, daemon=True).start()

    def _apply_duplicates(self, groups):
        try:
            self.sidebar_progress.stop()
        except Exception:
            pass
        self.dup_groups = groups
        self.dup_tree.delete(*self.dup_tree.get_children())
        total = 0
        for idx, g in enumerate(groups, 1):
            for f in g["files"]:
                total += 1
                self.dup_tree.insert("", "end", values=(idx, human_size(g["size"]), f))
        self.dup_status.set(f"{len(groups)} groups, {total} files.")

    def _export_duplicates(self):
        if not self.dup_groups:
            self._set_status("No groups to export.")
            return
        path = filedialog.asksaveasfilename(title="Export duplicate report",
                                            defaultextension=".txt",
                                            filetypes=[("Text", "*.txt"), ("All", "*.*")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("DUPLICATE FILE REPORT\n")
                f.write(f"Exported: {datetime.now()}\n\n")
                for idx, g in enumerate(self.dup_groups, 1):
                    f.write(f"Group {idx}  size={human_size(g['size'])}  "
                            f"hash={g['hash'][:16]}…\n")
                    for p in g["files"]:
                        f.write(f"    {p}\n")
                    f.write("\n")
            self._set_status("Report exported.")
        except Exception as e:
            messagebox.showerror("Export", str(e))

    # -----------------------------------------------------------------
    # LARGE / RECENT
    # -----------------------------------------------------------------
    def _on_find_large(self):
        roots = self._resolve_roots()
        if not roots:
            self._set_status("No scope.")
            return
        label = self.large_size_var.get()
        if label == "Custom":
            v = simpledialog.askstring("Custom Size", "e.g. 50MB, 1.5GB", parent=self.root)
            min_bytes = parse_size(v) if v else None
        else:
            min_bytes = parse_size(label)
        if not min_bytes:
            min_bytes = 100 * 1024 * 1024
        try:
            top_n = int(self.large_top_var.get())
        except Exception:
            top_n = 100
        self._set_status(f"Scanning for >{human_size(min_bytes)}…")
        try:
            self.sidebar_progress.start(12)
        except Exception:
            pass
        cancel = threading.Event()

        def work():
            items = []
            for root in roots:
                for dp, dn, fns in self._safe_walk(root, cancel):
                    for fn in fns:
                        if cancel.is_set():
                            break
                        fp = os.path.join(dp, fn)
                        try:
                            st = os.stat(fp)
                        except Exception:
                            continue
                        if st.st_size >= min_bytes:
                            items.append((fp, fn, st.st_size, st.st_mtime))
            items.sort(key=lambda t: t[2], reverse=True)
            items = items[:top_n]
            self.post(self._apply_large, items)
        threading.Thread(target=work, daemon=True).start()

    def _apply_large(self, items):
        try:
            self.sidebar_progress.stop()
        except Exception:
            pass
        self.large_tree.delete(*self.large_tree.get_children())
        for fp, fn, sz, mt in items:
            self.large_tree.insert("", "end", values=(fn, fp, human_size(sz), format_time(mt)))
        self._set_status(f"{len(items)} large files.")

    def _on_find_recent(self):
        label = self.recent_days_var.get()
        secs = {"24 hours": 86400, "7 days": 7 * 86400,
                "30 days": 30 * 86400, "90 days": 90 * 86400}.get(label, 7 * 86400)
        cutoff = time.time() - secs
        roots = self._resolve_roots()
        if not roots:
            self._set_status("No scope.")
            return
        self._set_status(f"Scanning files from last {label}…")
        try:
            self.sidebar_progress.start(12)
        except Exception:
            pass
        cancel = threading.Event()

        def work():
            items = []
            for root in roots:
                for dp, dn, fns in self._safe_walk(root, cancel):
                    for fn in fns:
                        if cancel.is_set():
                            break
                        fp = os.path.join(dp, fn)
                        try:
                            st = os.stat(fp)
                        except Exception:
                            continue
                        if st.st_mtime >= cutoff:
                            items.append((fp, fn, st.st_size, st.st_mtime))
            items.sort(key=lambda t: t[3], reverse=True)
            items = items[:5000]
            self.post(self._apply_recent, items)
        threading.Thread(target=work, daemon=True).start()

    def _apply_recent(self, items):
        try:
            self.sidebar_progress.stop()
        except Exception:
            pass
        self.recent_tree.delete(*self.recent_tree.get_children())
        for fp, fn, sz, mt in items:
            self.recent_tree.insert("", "end", values=(fn, fp, human_size(sz), format_time(mt)))
        self._set_status(f"{len(items)} recent files.")

    def _safe_walk(self, root, cancel_event):
        stack = [root]
        visited = set()
        while stack:
            if cancel_event.is_set():
                return
            d = stack.pop()
            try:
                rp = os.path.realpath(d)
                if rp in visited:
                    continue
                visited.add(rp)
            except Exception:
                continue
            try:
                dirs, files = [], []
                with os.scandir(d) as it:
                    for e in it:
                        try:
                            if e.is_dir(follow_symlinks=False):
                                dirs.append(e.name)
                            elif e.is_file(follow_symlinks=False):
                                files.append(e.name)
                        except Exception:
                            continue
                yield d, dirs, files
                for s in dirs:
                    stack.append(os.path.join(d, s))
            except (PermissionError, FileNotFoundError, OSError):
                continue

    # -----------------------------------------------------------------
    # HISTORY
    # -----------------------------------------------------------------
    def _history_file(self):
        return os.path.join(self.app_dir, "pc_search_history.json")

    def _load_history(self):
        try:
            with open(self._history_file(), "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                return [x for x in data if isinstance(x, str)]
        except Exception:
            pass
        return []

    def _save_history(self, query):
        if not query or not self.settings.get("history_enabled", True):
            return
        if query in self.history:
            self.history.remove(query)
        self.history.insert(0, query)
        self.history = self.history[:200]
        try:
            with open(self._history_file(), "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
        self._render_history()

    def _render_history(self):
        if not hasattr(self, "history_list"):
            return
        self.history_list.delete(0, "end")
        for h in self.history:
            self.history_list.insert("end", h)

    def _use_history_entry(self, event=None):
        sel = self.history_list.curselection()
        if not sel:
            return
        self.query_var.set(self.history_list.get(sel[0]))
        self._on_search()

    def _clear_history(self):
        if not messagebox.askyesno("Clear History", "Delete search history?"):
            return
        self.history = []
        try:
            os.remove(self._history_file())
        except Exception:
            pass
        self._render_history()
        self._set_status("History cleared.")

    def _open_drive(self, event=None):
        sel = self.drive_tree.selection()
        if not sel:
            return
        d = self.drive_tree.item(sel[0], "values")[0].rstrip("\\") + "\\"
        self.scope_drives = [d]
        self.scope_folders = []
        self.scope_var.set(f"Drive: {d}")

    # -----------------------------------------------------------------
    # MISC
    # -----------------------------------------------------------------
    def _refresh_all(self):
        self._refresh_drives_async()
        self._update_dashboard()
        self._render_history()
        self._set_status("Refreshed.")

    def _toggle_theme(self):
        cur = self.settings.get("theme", "dark")
        new = "light" if cur == "dark" else "dark"
        self.settings.set("theme", new)
        self.theme.apply(new)
        self.theme_btn.config(text=self._theme_label())
        self._set_status(f"Theme: {new}")

    def _open_settings(self):
        try:
            win = tk.Toplevel(self.root)
            win.title("Settings")
            win.configure(bg=COL_BG)
            win.geometry("470x520")
            win.resizable(False, False)
            win.transient(self.root)
        except Exception as e:
            messagebox.showerror("Settings", f"Could not open:\n{e}")
            return

        def row(label, widget):
            f = tk.Frame(win, bg=COL_BG)
            f.pack(fill="x", padx=14, pady=4)
            tk.Label(f, text=label, bg=COL_BG, fg=COL_TEXT, width=22,
                     anchor="w").pack(side="left")
            widget.pack(side="left", fill="x", expand=True)

        theme_var = tk.StringVar(value=self.settings.get("theme", "dark"))
        row("Theme:", ttk.Combobox(win, textvariable=theme_var,
                                   values=["dark", "light"], state="readonly"))

        maxr_var = tk.StringVar(value=str(self.settings.get("max_results", 5000)))
        row("Max results:", tk.Entry(win, textvariable=maxr_var, bg=COL_PANEL,
                                     fg=COL_TEXT, relief="flat",
                                     insertbackground=COL_ACCENT))

        cb_var = tk.StringVar(value=str(self.settings.get("max_content_bytes", 2 * 1024 * 1024)))
        row("Max content bytes:", tk.Entry(win, textvariable=cb_var, bg=COL_PANEL,
                                           fg=COL_TEXT, relief="flat",
                                           insertbackground=COL_ACCENT))

        hist_var = tk.BooleanVar(value=bool(self.settings.get("history_enabled", True)))
        hf = tk.Frame(win, bg=COL_BG)
        hf.pack(fill="x", padx=14, pady=4)
        tk.Checkbutton(hf, text="Enable search history", variable=hist_var,
                       bg=COL_BG, fg=COL_TEXT, selectcolor=COL_PANEL,
                       activebackground=COL_BG,
                       activeforeground=COL_ACCENT).pack(anchor="w")

        ai_var = tk.BooleanVar(value=bool(self.settings.get("auto_index_on_start", True)))
        af = tk.Frame(win, bg=COL_BG)
        af.pack(fill="x", padx=14, pady=4)
        tk.Checkbutton(af, text="Auto-build index on start", variable=ai_var,
                       bg=COL_BG, fg=COL_TEXT, selectcolor=COL_PANEL,
                       activebackground=COL_BG,
                       activeforeground=COL_ACCENT).pack(anchor="w")

        loc_var = tk.StringVar(value=self.settings.get("default_location", ""))
        lf = tk.Frame(win, bg=COL_BG)
        lf.pack(fill="x", padx=14, pady=4)
        tk.Label(lf, text="Default search location:", bg=COL_BG, fg=COL_TEXT,
                 width=22, anchor="w").pack(side="left")
        tk.Entry(lf, textvariable=loc_var, bg=COL_PANEL, fg=COL_TEXT,
                 relief="flat", insertbackground=COL_ACCENT).pack(
            side="left", fill="x", expand=True)
        tk.Button(lf, text="…", command=lambda: loc_var.set(
            filedialog.askdirectory(parent=win) or loc_var.get()),
            bg=COL_BTN, fg=COL_TEXT, relief="flat", bd=0, padx=8).pack(side="left", padx=4)

        def save():
            try:
                self.settings.set("theme", theme_var.get())
                self.settings.set("max_results", max(50, int(maxr_var.get())))
                self.settings.set("max_content_bytes", max(1024, int(cb_var.get())))
                self.settings.set("history_enabled", bool(hist_var.get()))
                self.settings.set("auto_index_on_start", bool(ai_var.get()))
                self.settings.set("default_location", loc_var.get().strip())
                self.theme.apply(self.settings.get("theme"))
                self.theme_btn.config(text=self._theme_label())
                win.destroy()
                self._set_status("Settings saved.")
            except Exception as e:
                messagebox.showerror("Settings", str(e), parent=win)

        btns = tk.Frame(win, bg=COL_BG)
        btns.pack(fill="x", padx=14, pady=10, side="bottom")
        tk.Button(btns, text="Save", command=save, bg=COL_ACCENT, fg="#062018",
                  relief="flat", bd=0, padx=16, pady=8,
                  font=("Segoe UI", 10, "bold")).pack(side="right")
        tk.Button(btns, text="Cancel", command=win.destroy, bg=COL_BTN, fg=COL_TEXT,
                  relief="flat", bd=0, padx=16, pady=8,
                  font=("Segoe UI", 10, "bold")).pack(side="right", padx=6)

    def _show_about(self):
        win = tk.Toplevel(self.root)
        win.title("About — " + APP_NAME)
        win.configure(bg=COL_BG)
        win.geometry("520x420")
        win.transient(self.root)
        c = tk.Canvas(win, bg=COL_BG, height=80, highlightthickness=0)
        c.pack(fill="x")
        self._draw_bolt(c, 60, 40)
        tk.Label(win, text=APP_NAME, bg=COL_BG, fg=COL_ACCENT,
                 font=("Segoe UI", 18, "bold")).pack()
        tk.Label(win, text=f"Version {APP_VERSION}", bg=COL_BG, fg=COL_TEXT_DIM,
                 font=("Segoe UI", 9)).pack()
        tk.Label(win, text="Ultra-fast universal file & software finder for Windows",
                 bg=COL_BG, fg=COL_TEXT, font=("Segoe UI", 10)).pack(pady=8)
        dev = tk.Frame(win, bg=COL_PANEL)
        dev.pack(fill="x", padx=20, pady=10, ipady=10)
        tk.Label(dev, text=DEV_CREDIT, bg=COL_PANEL, fg=COL_ACCENT,
                 font=("Segoe UI", 11, "bold")).pack(pady=(0, 6))
        for site in ["WWW.SOFTKEYBAZAR.COM", "WWW.SCITBOSS.COM", "WWW.CRACKYBAY.COM"]:
            l = tk.Label(dev, text=site, bg=COL_PANEL, fg=COL_BLUE,
                         font=("Segoe UI", 9, "underline"), cursor="hand2")
            l.pack()
            l.bind("<Button-1>", lambda e, s=site: webbrowser.open("http://" + s.lower()))
        tk.Label(win, text="Built with Python Standard Library + Tkinter.",
                 bg=COL_BG, fg=COL_TEXT_MUT, font=("Segoe UI", 8)).pack(pady=8)
        tk.Button(win, text="Close", command=win.destroy, bg=COL_ACCENT,
                  fg="#062018", relief="flat", bd=0, padx=18, pady=8,
                  font=("Segoe UI", 10, "bold")).pack(pady=8)

    def _open_tree_path(self, tree):
        sel = tree.selection()
        if not sel:
            return
        vals = tree.item(sel[0], "values")
        for v in vals:
            if isinstance(v, str) and ("\\" in v or "/" in v):
                open_path(v)
                return


# =====================================================================
def main():
    try:
        if sys.platform.startswith("win") and ctypes is not None:
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except Exception:
                pass
    except Exception:
        pass

    root = tk.Tk()
    try:
        MainApplication(root)
        root.mainloop()
    except Exception:
        traceback.print_exc()
        try:
            messagebox.showerror("Fatal Error", traceback.format_exc())
        except Exception:
            pass


if __name__ == "__main__":
    main()

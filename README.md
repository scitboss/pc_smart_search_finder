# ⚡ PC SMART SEARCH & FINDER

**Ultra-fast universal file & software finder for Windows.**

Search, locate, discover, filter and open almost anything on your Windows PC — instantly.

- ✅ **Windows 10 / 11**
- ✅ **Single Python file** — no external packages
- ✅ **No database, no external services**
- ✅ **Everything-style instant search** (via background index)
- ✅ **Real Windows data** — files, drives, registry, software
- ✅ **100% read-only scanning** — safe by design

---

## 👤 Developer Credit

**DEVELOPED BY: SHAWN CHOWDHURY**

- 🌐 WWW.SOFTKEYBAZAR.COM
- 🌐 WWW.SCITBOSS.COM
- 🌐 WWW.CRACKYBAY.COM

---

## 📋 Features at a Glance

| Module | Description |
|---|---|
| **Instant Search** | Type any keyword — files show up in milliseconds (after first index) |
| **Autocomplete** | Live suggestions from index, software cache, extensions, search history |
| **Universal Search** | Filename, partial name, extension, wildcard (`*.pdf`), folder, keyword, full path |
| **Deep Scan** | Recursively scans all selected drives, safe on permission errors, symlink-loop safe |
| **Smart Index** | JSON-backed in-memory index — parallel build across all drives |
| **Installed Software** | Reads HKLM + HKCU (incl. WOW6432Node) uninstall registry keys |
| **Content Search** | Searches text inside `.txt`, `.py`, `.json`, `.xml`, `.log`, `.csv`, `.html`, `.js`, `.md`, `.ini`, etc. |
| **Duplicate Finder** | Size bucket + SHA-256 verification |
| **Large File Finder** | Top-N files above a chosen size |
| **Recent File Finder** | Files modified in last 24h / 7d / 30d / 90d |
| **Drive Explorer** | Capacity, label, filesystem, free/used |
| **Search History** | Saves queries; click to repeat; can be disabled |
| **Right-click menu** | Open / Open Location / Copy Path / Copy Name / Properties / Refresh |
| **Export** | CSV and TXT |
| **Themes** | Dark / Light |
| **Settings** | Persisted to `pc_search_settings.json` next to the script |
| **Keyboard shortcuts** | Ctrl+F, Ctrl+R, Ctrl+E, Ctrl+L, F5, Esc, Enter |

---

## 💻 Requirements

- **Python 3.10 or newer** (only needed to run the source `.py`)
- **Windows 10 / 11**
- No `pip install` needed for running the source — the app uses **only** the Python Standard Library and Tkinter.

> To build the standalone `.exe` you only need `pyinstaller` at build time (see **Build EXE** below). The generated `.exe` requires **no Python installation**.

---

## 🚀 Installation & Running

```
git clone https://github.com/scitboss/pc_smart_search_finder.git
cd pc_smart_search_finder
python pc_smart_search_finder.py
```

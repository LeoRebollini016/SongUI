# -*- coding: utf-8 -*-
import json
import os
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import yt_dlp

# ─── Persistent config ────────────────────────────────────────────────────────
CONFIG_PATH = Path.home() / ".songdownloader_config.json"
DEFAULT_DOWNLOAD_DIR = str(Path.home() / "Downloads")

FORMATS = {
    'mp3':  {'preferredcodec': 'mp3', 'preferredquality': '192'},
    'wav':  {'preferredcodec': 'wav'},
    'flac': {'preferredcodec': 'flac'},
    'm4a':  {'preferredcodec': 'm4a'},
    'opus': {'preferredcodec': 'opus'},
    'rsm':  {'preferredcodec': 'mp3', 'preferredquality': '192'},
    'rstm': {'preferredcodec': 'mp3', 'preferredquality': '192'},
    'webm': {'preferredcodec': 'opus'},
}

# ─── Design tokens ────────────────────────────────────────────────────────────
BG          = "#f4f6fb"
CARD_BG     = "#ffffff"
ACCENT      = "#6d28d9"
ACCENT_DK   = "#4c1d95"
ACCENT_LT   = "#ede9fe"
TEXT        = "#1e1b4b"
TEXT_MUTED  = "#6b7280"
BORDER      = "#ddd6fe"
LOG_BG      = "#1e1e2e"
LOG_FG      = "#a5b4fc"
HEADER_BG   = "#4c1d95"
HEADER_FG   = "#ffffff"
HEADER_SUB  = "#c4b5fd"
GREEN       = "#4ade80"
RED         = "#f87171"
YELLOW      = "#fbbf24"

FONT_UI     = ("Segoe UI", 10)
FONT_BOLD   = ("Segoe UI", 10, "bold")
FONT_TITLE  = ("Segoe UI", 15, "bold")
FONT_SMALL  = ("Segoe UI", 8)
FONT_MONO   = ("Consolas", 9)


class SongDownloaderApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Song Downloader")
        self.resizable(False, False)
        self._entries = []
        self._config  = self._load_config()
        self._setup_styles()
        self._build_ui()

    # ─── Config persistence ───────────────────────────────────────────────────

    def _load_config(self) -> dict:
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return {}

    def _save_config(self):
        self._config["download_dir"] = self._dir_var.get()
        self._config["last_format"]  = self._format_var.get()
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(self._config, f, indent=2, ensure_ascii=False)
        except OSError:
            pass

    # ─── Styles ───────────────────────────────────────────────────────────────

    def _setup_styles(self):
        self.configure(bg=BG)
        s = ttk.Style(self)
        s.theme_use("clam")

        s.configure(".",           background=BG,      foreground=TEXT,      font=FONT_UI)
        s.configure("TFrame",      background=BG)
        s.configure("TLabel",      background=BG,      foreground=TEXT,      font=FONT_UI)
        s.configure("Muted.TLabel",background=BG,      foreground=TEXT_MUTED,font=FONT_SMALL)

        s.configure("TLabelframe",
                    background=CARD_BG, foreground=TEXT_MUTED,
                    relief="solid", bordercolor=BORDER, borderwidth=1)
        s.configure("TLabelframe.Label",
                    background=CARD_BG, foreground=ACCENT,
                    font=("Segoe UI", 9, "bold"))

        s.configure("TEntry",
                    fieldbackground=CARD_BG, foreground=TEXT,
                    bordercolor=BORDER, insertcolor=TEXT,
                    padding=(8, 5))
        s.map("TEntry", bordercolor=[("focus", ACCENT)])

        s.configure("TCombobox",
                    fieldbackground=CARD_BG, foreground=TEXT,
                    bordercolor=BORDER, padding=(8, 5))
        s.map("TCombobox",
              fieldbackground=[("readonly", CARD_BG)],
              bordercolor=[("focus", ACCENT)])

        # Primary button – purple fill
        s.configure("Primary.TButton",
                    background=ACCENT,   foreground="#ffffff",
                    font=FONT_BOLD,      padding=(18, 9),
                    borderwidth=0,       relief="flat")
        s.map("Primary.TButton",
              background=[("active", ACCENT_DK), ("disabled", "#c4b5fd")],
              foreground=[("disabled", "#ede9fe")])

        # Secondary button – ghost / outline style
        s.configure("Secondary.TButton",
                    background=ACCENT_LT, foreground=ACCENT,
                    font=FONT_UI,         padding=(12, 8),
                    borderwidth=0,        relief="flat")
        s.map("Secondary.TButton",
              background=[("active", BORDER), ("disabled", "#f5f3ff")],
              foreground=[("disabled", "#a78bfa")])

        s.configure("TProgressbar",
                    troughcolor=BORDER, background=ACCENT,
                    thickness=10,       borderwidth=0)

        s.configure("TScrollbar",
                    background=BORDER,  troughcolor=BG,
                    borderwidth=0,      arrowsize=12)

    # ─── UI construction ──────────────────────────────────────────────────────

    def _build_ui(self):
        P = 14   # outer padding constant

        # ── Header ────────────────────────────────────────────────────────────
        hdr = tk.Frame(self, bg=HEADER_BG)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.columnconfigure(0, weight=1)

        tk.Label(hdr, text="🎵  SongUI",
                 bg=HEADER_BG, fg=HEADER_FG, font=FONT_TITLE,
                 pady=12).grid(row=0, column=0)
        tk.Label(hdr, text="Download songs from YouTube and more",
                 bg=HEADER_BG, fg=HEADER_SUB, font=FONT_SMALL).grid(row=1, column=0, pady=(0, 10))

        # ── Main body ─────────────────────────────────────────────────────────
        body = ttk.Frame(self, padding=(P, P, P, P))
        body.grid(row=1, column=0, sticky="nsew")
        body.columnconfigure(0, weight=1)

        # ── Search ────────────────────────────────────────────────────────────
        srch = ttk.LabelFrame(body, text="  Search  ")
        srch.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        srch.columnconfigure(0, weight=1)

        si = ttk.Frame(srch, padding=(10, 8, 10, 10), style="TFrame")
        si.grid(row=0, column=0, sticky="ew")
        si.columnconfigure(0, weight=1)
        # inner white bg
        si.configure(style="TFrame")

        self._query_var  = tk.StringVar()
        self._query_entry = ttk.Entry(si, textvariable=self._query_var, width=60)
        self._query_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self._query_entry.bind("<Return>", lambda _e: self._on_search())

        self._search_btn = ttk.Button(si, text="🔍  Search",
                                      command=self._on_search,
                                      style="Secondary.TButton")
        self._search_btn.grid(row=0, column=1)

        # ── Results ───────────────────────────────────────────────────────────
        res = ttk.LabelFrame(body, text="  Results  ")
        res.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        res.columnconfigure(0, weight=1)

        ri = ttk.Frame(res, padding=(10, 8, 10, 10))
        ri.grid(row=0, column=0, sticky="ew")
        ri.columnconfigure(0, weight=1)

        self._listbox = tk.Listbox(
            ri, height=7, width=74,
            activestyle="dotbox", selectmode=tk.SINGLE,
            font=FONT_MONO,
            bg=CARD_BG, fg=TEXT,
            selectbackground=ACCENT, selectforeground="#ffffff",
            borderwidth=1, relief="solid",
            highlightthickness=1, highlightcolor=BORDER,
            highlightbackground=BORDER,
        )
        self._listbox.grid(row=0, column=0, sticky="ew")

        sb = ttk.Scrollbar(ri, orient=tk.VERTICAL, command=self._listbox.yview)
        sb.grid(row=0, column=1, sticky="ns", padx=(6, 0))
        self._listbox.configure(yscrollcommand=sb.set)

        # ── Download folder ───────────────────────────────────────────────────
        fld = ttk.LabelFrame(body, text="  Download folder  ")
        fld.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        fld.columnconfigure(0, weight=1)

        fi = ttk.Frame(fld, padding=(10, 8, 10, 10))
        fi.grid(row=0, column=0, sticky="ew")
        fi.columnconfigure(0, weight=1)

        saved_dir = self._config.get("download_dir", DEFAULT_DOWNLOAD_DIR)
        self._dir_var = tk.StringVar(value=saved_dir)

        dir_entry = ttk.Entry(fi, textvariable=self._dir_var, state="readonly", width=55)
        dir_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        ttk.Button(fi, text="📁  Browse",
                   command=self._on_browse,
                   style="Secondary.TButton").grid(row=0, column=1)

        # ── Format + Download ─────────────────────────────────────────────────
        act = ttk.Frame(body)
        act.grid(row=3, column=0, sticky="ew", pady=(0, 10))
        act.columnconfigure(0, weight=1)

        fmt_grp = ttk.Frame(act)
        fmt_grp.grid(row=0, column=0, sticky="w")

        ttk.Label(fmt_grp, text="Format:").grid(row=0, column=0, padx=(0, 8))

        self._format_var = tk.StringVar(value=self._config.get("last_format", "mp3"))
        fmt_cb = ttk.Combobox(fmt_grp, textvariable=self._format_var,
                              values=list(FORMATS.keys()),
                              state="readonly", width=9)
        fmt_cb.grid(row=0, column=1)
        fmt_cb.bind("<<ComboboxSelected>>", lambda _e: self._save_config())

        self._dl_btn = ttk.Button(act, text="⬇  Download",
                                  command=self._on_download,
                                  style="Primary.TButton")
        self._dl_btn.grid(row=0, column=1, sticky="e")

        # ── Progress bar ──────────────────────────────────────────────────────
        prog_row = ttk.Frame(body)
        prog_row.grid(row=4, column=0, sticky="ew", pady=(0, 10))
        prog_row.columnconfigure(0, weight=1)

        self._progress = ttk.Progressbar(prog_row, mode="determinate")
        self._progress.grid(row=0, column=0, sticky="ew")

        self._pct_lbl = ttk.Label(prog_row, text="", style="Muted.TLabel")
        self._pct_lbl.grid(row=0, column=1, padx=(10, 0))

        # ── Log ───────────────────────────────────────────────────────────────
        log_frm = ttk.LabelFrame(body, text="  Log  ")
        log_frm.grid(row=5, column=0, sticky="ew", pady=(0, 0))
        log_frm.columnconfigure(0, weight=1)

        li = ttk.Frame(log_frm, padding=(10, 8, 10, 10))
        li.grid(row=0, column=0, sticky="ew")
        li.columnconfigure(0, weight=1)

        self._log = tk.Text(
            li, height=7, state="disabled",
            font=FONT_MONO, wrap="word",
            bg=LOG_BG, fg=LOG_FG,
            insertbackground="#ffffff",
            borderwidth=0, relief="flat",
            padx=6, pady=6,
        )
        self._log.grid(row=0, column=0, sticky="ew")

        log_sb = ttk.Scrollbar(li, orient=tk.VERTICAL, command=self._log.yview)
        log_sb.grid(row=0, column=1, sticky="ns", padx=(6, 0))
        self._log.configure(yscrollcommand=log_sb.set)

        self._log.tag_configure("ok",   foreground=GREEN)
        self._log.tag_configure("err",  foreground=RED)
        self._log.tag_configure("warn", foreground=YELLOW)
        self._log.tag_configure("dim",  foreground="#64748b")

        # ── Status bar ────────────────────────────────────────────────────────
        self._status_var = tk.StringVar(value="Ready")
        status_bar = tk.Frame(self, bg=ACCENT_DK, pady=5)
        status_bar.grid(row=2, column=0, sticky="ew")
        tk.Label(status_bar, textvariable=self._status_var,
                 bg=ACCENT_DK, fg=HEADER_SUB, font=FONT_SMALL,
                 anchor="w").grid(row=0, column=0, padx=14)

    # ─── Helpers ──────────────────────────────────────────────────────────────

    def _log_write(self, text: str, tag: str = ""):
        def _w():
            self._log.configure(state="normal")
            self._log.insert("end", text + "\n", tag)
            self._log.see("end")
            self._log.configure(state="disabled")
        self.after(0, _w)

    def _set_status(self, text: str):
        self.after(0, lambda: self._status_var.set(text))

    def _set_busy(self, busy: bool):
        state = "disabled" if busy else "normal"
        for w in (self._search_btn, self._dl_btn, self._query_entry):
            w.configure(state=state)

    def _reset_progress(self):
        self._progress["value"] = 0
        self._pct_lbl.configure(text="")

    # ─── Callbacks ────────────────────────────────────────────────────────────

    def _on_browse(self):
        chosen = filedialog.askdirectory(
            title="Select download folder",
            initialdir=self._dir_var.get(),
        )
        if chosen:
            self._dir_var.set(chosen)
            self._save_config()

    def _on_search(self):
        query = self._query_var.get().strip()
        if not query:
            messagebox.showwarning("Empty input", "Please enter a song name or URL.")
            return

        self._listbox.delete(0, tk.END)
        self._entries.clear()
        self._reset_progress()

        if query.startswith("http://") or query.startswith("https://"):
            self._log_write("URL detected — press Download to start.", "warn")
            self._listbox.insert(tk.END, "  [Direct URL — will download immediately]")
            self._entries.append({"webpage_url": query, "title": query})
            self._listbox.selection_set(0)
            self._set_status("URL ready. Choose format and click Download.")
            return

        threading.Thread(target=self._search_worker, args=(query,), daemon=True).start()

    def _search_worker(self, query: str):
        self.after(0, lambda: self._set_busy(True))
        self._set_status(f"Searching for \"{query}\"…")
        self._log_write(f"Searching: {query} …", "dim")
        try:
            with yt_dlp.YoutubeDL({'quiet': True, 'no_warnings': True}) as ydl:
                info = ydl.extract_info(f"ytsearch5:{query}", download=False)
            entries = info.get('entries', [])
            if not entries:
                self._log_write("No results found.", "warn")
                self._set_status("No results found.")
                return

            self._entries = entries

            def _populate():
                self._listbox.delete(0, tk.END)
                for i, e in enumerate(entries, start=1):
                    title    = e.get('title', 'No title')
                    uploader = e.get('uploader', 'Unknown')
                    dur      = e.get('duration')
                    dur_str  = f"{dur // 60}:{dur % 60:02d}" if dur else "?"
                    line = f"  {i})  {title[:42]:<44}  {uploader[:18]:<20}  {dur_str}"
                    self._listbox.insert(tk.END, line)
                self._log_write(f"Found {len(entries)} result(s).", "ok")
                self._set_status(f"{len(entries)} result(s) found. Select one and click Download.")

            self.after(0, _populate)
        except Exception as exc:
            self._log_write(f"Search error: {exc}", "err")
            self._set_status("Search failed.")
        finally:
            self.after(0, lambda: self._set_busy(False))

    def _on_download(self):
        selection = self._listbox.curselection()
        if not selection:
            messagebox.showwarning("No selection", "Please select a result from the list.")
            return
        if not self._entries:
            messagebox.showwarning("No results", "Please search first.")
            return

        idx     = selection[0]
        entry   = self._entries[idx]
        url     = entry.get('webpage_url') or entry.get('url')
        title   = entry.get('title', url)
        fmt_key = self._format_var.get()

        self._reset_progress()
        threading.Thread(
            target=self._download_worker,
            args=(url, title, fmt_key),
            daemon=True,
        ).start()

    def _download_worker(self, url: str, title: str, fmt_key: str):
        self.after(0, lambda: self._set_busy(True))
        self._log_write(f"Downloading [{fmt_key.upper()}]:  {title}", "dim")
        self._set_status(f"Downloading: {title[:55]}")

        dest_dir = self._dir_var.get() or DEFAULT_DOWNLOAD_DIR
        os.makedirs(dest_dir, exist_ok=True)

        def _progress_hook(d):
            if d['status'] == 'downloading':
                total      = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
                downloaded = d.get('downloaded_bytes', 0)
                if total:
                    pct = downloaded / total * 100
                    self.after(0, lambda p=pct: self._progress.configure(value=p))
                    self.after(0, lambda p=pct: self._pct_lbl.configure(text=f"{p:.0f}%"))
                speed = d.get('_speed_str', '').strip()
                eta   = d.get('_eta_str',   '').strip()
                if speed:
                    self.after(0, lambda s=speed, e=eta:
                        self._log_write(f"  {s}  ETA {e}", "dim"))
            elif d['status'] == 'finished':
                self.after(0, lambda: self._progress.configure(value=100))
                self.after(0, lambda: self._pct_lbl.configure(text="100%"))
                self.after(0, lambda: self._log_write("Post-processing…", "dim"))

        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{'key': 'FFmpegExtractAudio', **FORMATS[fmt_key]}],
            'outtmpl': os.path.join(dest_dir, '%(title)s.%(ext)s'),
            'noplaylist':    True,
            'no_warnings':   True,
            'progress_hooks': [_progress_hook],
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            self._log_write(f"✔  Done!  Saved as {fmt_key.upper()} → {dest_dir}", "ok")
            self._set_status(f"Done! Saved to {dest_dir}")
        except Exception as exc:
            self._log_write(f"✘  Download error: {exc}", "err")
            self._set_status("Download failed.")
        finally:
            self.after(0, lambda: self._set_busy(False))


if __name__ == "__main__":
    app = SongDownloaderApp()
    app.mainloop()

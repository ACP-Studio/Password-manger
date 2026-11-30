"""
SafeVault - a simple offline desktop password manager.

- Everything is stored in ONE encrypted file on your computer (never online).
- Encryption: Fernet (AES-128-CBC + HMAC) with a key derived from your
  master password using scrypt.
- Requires:  pip install cryptography
"""

import base64
import csv
import json
import os
import secrets
import string
import sys
import tkinter as tk
import uuid
import webbrowser
from tkinter import filedialog, messagebox, ttk
from urllib.parse import urlparse

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

APP_NAME = "SafeVault"
CLIPBOARD_CLEAR_MS = 20_000      # clear copied password after 20 s
AUTO_LOCK_MS = 5 * 60_000        # lock after 5 minutes of inactivity
DEFAULT_CATEGORIES = ["Social Media", "Learning", "Work", "Shopping", "Finance", "Entertainment"]


def vault_path():
    folder = os.path.join(os.path.expanduser("~"), ".safevault")
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, "vault.dat")


# --------------------------------------------------------------------------
# Vault (storage + encryption)
# --------------------------------------------------------------------------
class Vault:
    def __init__(self, path):
        self.path = path
        self.salt = None
        self.key = None
        self.entries = []
        self.categories = []

    def exists(self):
        return os.path.exists(self.path)

    @staticmethod
    def _derive(password, salt):
        kdf = Scrypt(salt=salt, length=32, n=2 ** 15, r=8, p=1)
        return base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))

    def create(self, password):
        self.salt = os.urandom(16)
        self.key = self._derive(password, self.salt)
        self.entries = []
        self.categories = list(DEFAULT_CATEGORIES)
        self.save()

    def unlock(self, password):
        with open(self.path, "r", encoding="utf-8") as f:
            blob = json.load(f)
        salt = base64.b64decode(blob["salt"])
        key = self._derive(password, salt)
        try:
            data = Fernet(key).decrypt(blob["data"].encode("utf-8"))
        except InvalidToken:
            return False
        self.salt, self.key = salt, key
        loaded = json.loads(data.decode("utf-8"))
        if isinstance(loaded, list):  # older vault format
            self.entries, self.categories = loaded, list(DEFAULT_CATEGORIES)
        else:
            self.entries = loaded.get("entries", [])
            self.categories = loaded.get("categories", list(DEFAULT_CATEGORIES))
        return True

    def lock(self):
        self.key = None
        self.entries = []
        self.categories = []

    def save(self):
        token = Fernet(self.key).encrypt(json.dumps({"entries": self.entries, "categories": self.categories}).encode("utf-8"))
        blob = {"salt": base64.b64encode(self.salt).decode(), "data": token.decode()}
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(blob, f)
        os.replace(tmp, self.path)  # atomic: never leaves a half-written vault

    def change_master(self, new_password):
        self.salt = os.urandom(16)
        self.key = self._derive(new_password, self.salt)
        self.save()


def generate_password(length=18):
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
    while True:
        pw = "".join(secrets.choice(alphabet) for _ in range(length))
        if (any(c.islower() for c in pw) and any(c.isupper() for c in pw)
                and any(c.isdigit() for c in pw)
                and any(c in "!@#$%^&*()-_=+" for c in pw)):
            return pw


def normalize_url(url):
    url = (url or "").strip()
    if not url:
        return ""
    if "://" not in url:
        url = "https://" + url
    return url if urlparse(url).scheme in ("http", "https") else ""


# --------------------------------------------------------------------------
# Entry dialog (add / edit)
# --------------------------------------------------------------------------
class EntryDialog(tk.Toplevel):
    def __init__(self, parent, entry=None):
        super().__init__(parent)
        self.title("Edit entry" if entry else "Add entry")
        self.resizable(False, False)
        self.result = None
        entry = entry or {}

        frm = ttk.Frame(self, padding=15)
        frm.grid()

        self.site = tk.StringVar(value=entry.get("site", ""))
        self.url = tk.StringVar(value=entry.get("url", ""))
        self.user = tk.StringVar(value=entry.get("username", ""))
        self.pw = tk.StringVar(value=entry.get("password", ""))

        ttk.Label(frm, text="Site / App").grid(row=0, column=0, sticky="w", pady=4)
        site_e = ttk.Entry(frm, textvariable=self.site, width=34)
        site_e.grid(row=0, column=1, columnspan=2, pady=4)

        ttk.Label(frm, text="Website URL").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=self.url, width=34).grid(row=1, column=1, columnspan=2, pady=4)

        ttk.Label(frm, text="Username / Email").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=self.user, width=34).grid(row=2, column=1, columnspan=2, pady=4)

        ttk.Label(frm, text="Password").grid(row=3, column=0, sticky="w", pady=4)
        self.pw_entry = ttk.Entry(frm, textvariable=self.pw, width=34, show="•")
        self.pw_entry.grid(row=3, column=1, columnspan=2, pady=4)

        opts = ttk.Frame(frm)
        opts.grid(row=4, column=1, columnspan=2, sticky="w")
        self.show = tk.BooleanVar(value=False)
        ttk.Checkbutton(opts, text="Show", variable=self.show,
                        command=self._toggle).pack(side="left")
        ttk.Button(opts, text="Generate strong password",
                   command=lambda: self.pw.set(generate_password())).pack(side="left", padx=10)

        ttk.Label(frm, text="Notes").grid(row=5, column=0, sticky="nw", pady=4)
        self.notes = tk.Text(frm, width=34, height=4)
        self.notes.grid(row=5, column=1, columnspan=2, pady=4)
        self.notes.insert("1.0", entry.get("notes", ""))

        btns = ttk.Frame(frm)
        btns.grid(row=6, column=1, columnspan=2, sticky="e", pady=(10, 0))
        ttk.Button(btns, text="Cancel", command=self.destroy).pack(side="right", padx=(6, 0))
        ttk.Button(btns, text="Save", command=self._save).pack(side="right")

        site_e.focus_set()
        self.bind("<Escape>", lambda e: self.destroy())
        self.transient(parent)
        self.grab_set()
        self.wait_window(self)

    def _toggle(self):
        self.pw_entry.config(show="" if self.show.get() else "•")

    def _save(self):
        if not self.site.get().strip():
            messagebox.showwarning(APP_NAME, "Please enter a site or app name.", parent=self)
            return
        self.result = {
            "site": self.site.get().strip(),
            "url": self.url.get().strip(),
            "username": self.user.get().strip(),
            "password": self.pw.get(),
            "notes": self.notes.get("1.0", "end").strip(),
        }
        self.destroy()


# --------------------------------------------------------------------------
# Main application
# --------------------------------------------------------------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("720x460")
        self.minsize(600, 380)
        self.vault = Vault(vault_path())
        self.lock_job = None
        self.clip_job = None
        self.current = None
        self.show_login()

        for ev in ("<Key>", "<Button>", "<Motion>"):
            self.bind_all(ev, self._activity, add="+")

    def _clear(self):
        if self.current is not None:
            self.current.destroy()
        self.current = ttk.Frame(self, padding=20)
        self.current.pack(fill="both", expand=True)

    # ---------------- login / setup ----------------
    def show_login(self):
        self.vault.lock()
        self._clear()
        f = self.current
        creating = not self.vault.exists()

        ttk.Label(f, text="🔐 " + APP_NAME, font=("Segoe UI", 20, "bold")).pack(pady=(30, 5))
        ttk.Label(f, text=("Create a master password" if creating
                           else "Enter your master password")).pack(pady=(0, 15))

        self.mp = tk.StringVar()
        self.mp2 = tk.StringVar()
        e1 = ttk.Entry(f, textvariable=self.mp, show="•", width=32)
        e1.pack(pady=4)
        e1.focus_set()

        if creating:
            ttk.Label(f, text="Confirm master password").pack(pady=(8, 0))
            e2 = ttk.Entry(f, textvariable=self.mp2, show="•", width=32)
            e2.pack(pady=4)
            ttk.Label(f, foreground="#a33", wraplength=380, justify="center",
                      text="If you forget this password your data CANNOT be recovered. "
                           "Choose something long that you will remember.").pack(pady=10)
            action = self._create
            e2.bind("<Return>", lambda e: action())
        else:
            action = self._login
            e1.bind("<Return>", lambda e: action())

        ttk.Button(f, text="Create vault" if creating else "Unlock", command=action).pack(pady=10)

    def _create(self):
        pw = self.mp.get()
        if len(pw) < 8:
            messagebox.showwarning(APP_NAME, "Master password must be at least 8 characters.")
            return
        if pw != self.mp2.get():
            messagebox.showwarning(APP_NAME, "Passwords do not match.")
            return
        self.vault.create(pw)
        self.show_main()

    def _login(self):
        try:
            ok = self.vault.unlock(self.mp.get())
        except Exception as exc:
            messagebox.showerror(APP_NAME, f"Could not read the vault file:\n{exc}")
            return
        if not ok:
            messagebox.showerror(APP_NAME, "Wrong master password.")
            self.mp.set("")
            return
        self.show_main()

    # ---------------- main screen ----------------
    def show_main(self):
        self._clear()
        f = self.current

        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Label(top, text="Search").pack(side="left")
        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *a: self.refresh())
        ttk.Entry(top, textvariable=self.search, width=30).pack(side="left", padx=8)
        ttk.Button(top, text="Lock", command=self.show_login).pack(side="right")
        ttk.Button(top, text="Change master password",
                   command=self.change_master).pack(side="right", padx=6)
        ttk.Button(top, text="Import CSV", command=self.import_csv).pack(side="right")

        mid = ttk.Frame(f)
        mid.pack(fill="both", expand=True, pady=10)
        self.tree = ttk.Treeview(mid, columns=("site", "user"), show="headings",
                                 selectmode="browse")
        self.tree.heading("site", text="Site / App")
        self.tree.heading("user", text="Username")
        self.tree.column("site", width=250)
        self.tree.column("user", width=280)
        sb = ttk.Scrollbar(mid, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<Double-1>", lambda e: self.edit())

        bot = ttk.Frame(f)
        bot.pack(fill="x")
        ttk.Button(bot, text="＋ Add", command=self.add).pack(side="left")
        ttk.Button(bot, text="Edit", command=self.edit).pack(side="left", padx=6)
        ttk.Button(bot, text="Delete", command=self.delete).pack(side="left")
        ttk.Button(bot, text="Open site", command=self.open_site).pack(side="left", padx=6)
        ttk.Button(bot, text="Copy password", command=self.copy_pw).pack(side="right")
        ttk.Button(bot, text="Copy username", command=self.copy_user).pack(side="right", padx=6)

        self.status = ttk.Label(f, text="", foreground="#555")
        self.status.pack(anchor="w", pady=(6, 0))
        self.refresh()
        self._activity()

    def refresh(self):
        q = self.search.get().lower().strip()
        self.tree.delete(*self.tree.get_children())
        for e in sorted(self.vault.entries, key=lambda x: x["site"].lower()):
            if q in e["site"].lower() or q in e["username"].lower():
                self.tree.insert("", "end", iid=e["id"], values=(e["site"], e["username"]))

    def _selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo(APP_NAME, "Select an entry first.")
            return None
        return next(e for e in self.vault.entries if e["id"] == sel[0])

    def add(self):
        dlg = EntryDialog(self)
        if dlg.result:
            dlg.result["id"] = uuid.uuid4().hex
            self.vault.entries.append(dlg.result)
            self.vault.save()
            self.refresh()

    def edit(self):
        entry = self._selected()
        if not entry:
            return
        dlg = EntryDialog(self, entry)
        if dlg.result:
            entry.update(dlg.result)
            self.vault.save()
            self.refresh()

    def delete(self):
        entry = self._selected()
        if entry and messagebox.askyesno(APP_NAME, f"Delete '{entry['site']}'?"):
            self.vault.entries.remove(entry)
            self.vault.save()
            self.refresh()

    def _copy(self, text, label, auto_clear):
        self.clipboard_clear()
        self.clipboard_append(text)
        self.status.config(text=f"{label} copied" +
                           (f" (clipboard clears in {CLIPBOARD_CLEAR_MS // 1000}s)" if auto_clear else ""))
        if auto_clear:
            if self.clip_job:
                self.after_cancel(self.clip_job)
            self.clip_job = self.after(CLIPBOARD_CLEAR_MS, self._clear_clipboard)

    def _clear_clipboard(self):
        try:
            self.clipboard_clear()
            self.clipboard_append("")
            self.status.config(text="Clipboard cleared")
        except tk.TclError:
            pass

    def copy_pw(self):
        e = self._selected()
        if e:
            self._copy(e["password"], "Password", True)

    def copy_user(self):
        e = self._selected()
        if e:
            self._copy(e["username"], "Username", False)

    def open_site(self):
        e = self._selected()
        if not e:
            return
        url = normalize_url(e.get("url", ""))
        if not url:
            messagebox.showinfo(APP_NAME, "This entry has no website URL. Use Edit to add one.")
            return
        webbrowser.open(url)

    def import_csv(self):
        path = filedialog.askopenfilename(
            title="Choose the CSV exported from Chrome",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if not path:
            return
        added = skipped = 0
        try:
            with open(path, "r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
                    url = row.get("url", "")
                    site = row.get("name") or (urlparse(url).hostname or url)
                    user = row.get("username", "")
                    pw = row.get("password", "")
                    if not site or not pw:
                        skipped += 1
                        continue
                    if any(e["site"] == site and e["username"] == user and e["password"] == pw
                           for e in self.vault.entries):
                        skipped += 1
                        continue
                    self.vault.entries.append({
                        "id": uuid.uuid4().hex, "site": site, "url": url,
                        "username": user, "password": pw, "notes": row.get("note", "")})
                    added += 1
        except Exception as exc:
            messagebox.showerror(APP_NAME, f"Could not import this file:\n{exc}")
            return
        self.vault.save()
        self.refresh()
        messagebox.showinfo(APP_NAME, f"Imported {added} entries ({skipped} skipped as empty or duplicate).")
        if messagebox.askyesno(
                APP_NAME,
                "The CSV file contains your passwords in plain text.\n\n"
                "Delete it now?"):
            try:
                os.remove(path)
            except OSError as exc:
                messagebox.showwarning(APP_NAME, f"Could not delete it:\n{exc}")

    def change_master(self):
        win = tk.Toplevel(self)
        win.title("Change master password")
        win.resizable(False, False)
        frm = ttk.Frame(win, padding=15)
        frm.pack()
        a, b = tk.StringVar(), tk.StringVar()
        ttk.Label(frm, text="New master password").pack(anchor="w")
        ttk.Entry(frm, textvariable=a, show="•", width=32).pack(pady=4)
        ttk.Label(frm, text="Confirm").pack(anchor="w")
        ttk.Entry(frm, textvariable=b, show="•", width=32).pack(pady=4)

        def go():
            if len(a.get()) < 8:
                messagebox.showwarning(APP_NAME, "At least 8 characters.", parent=win)
            elif a.get() != b.get():
                messagebox.showwarning(APP_NAME, "Passwords do not match.", parent=win)
            else:
                self.vault.change_master(a.get())
                messagebox.showinfo(APP_NAME, "Master password changed.", parent=win)
                win.destroy()

        ttk.Button(frm, text="Change", command=go).pack(pady=8)
        win.transient(self)
        win.grab_set()

    # ---------------- auto-lock ----------------
    def _activity(self, _event=None):
        if self.lock_job:
            self.after_cancel(self.lock_job)
            self.lock_job = None
        if self.vault.key is not None:
            self.lock_job = self.after(AUTO_LOCK_MS, self._auto_lock)

    def _auto_lock(self):
        for w in self.winfo_children():
            if isinstance(w, tk.Toplevel):
                w.destroy()
        self.show_login()


if __name__ == "__main__":
    App().mainloop()

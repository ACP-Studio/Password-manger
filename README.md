# SafeVault

An offline desktop password manager with a dark-green "frosted glass" interface that matches your ACP-Studio website.
Everything is stored in an encrypted file on your own computer. Nothing is ever sent over the internet.

---

## Contents

1. [Files in this folder](#1-files-in-this-folder)
2. [Install and run](#2-install-and-run)
3. [Make it a real app (icon and taskbar)](#3-make-it-a-real-app-icon-and-taskbar)
4. [Where your data lives](#4-where-your-data-lives)
5. [Logging in and usernames](#5-logging-in-and-usernames)
6. [The four layouts](#6-the-four-layouts)
7. [Working with passwords](#7-working-with-passwords)
8. [Categories](#8-categories)
9. [Search and filters](#9-search-and-filters)
10. [Import from Chrome](#10-import-from-chrome)
11. [Change the master password](#11-change-the-master-password)
12. [Appearance settings (no coding needed)](#12-appearance-settings-no-coding-needed)
13. [Security: how it protects you](#13-security-how-it-protects-you)
14. [Things you can change in the code](#14-things-you-can-change-in-the-code)
15. [Shortcuts and mouse actions](#15-shortcuts-and-mouse-actions)
16. [Troubleshooting](#16-troubleshooting)
17. [Limits and honest notes](#17-limits-and-honest-notes)

---

## 1. Files in this folder

| File | What it is |
|---|---|
| `safevault_ui.py` | The main app: the whole interface (layouts, animations, settings). **Run this one.** |
| `password_manager.py` | The vault engine (encryption, saving, password generator). `safevault_ui.py` needs it **in the same folder**. It also contains your first, simple window-style version, which still works on its own. |
| `safevault.ico` | The app icon (Windows icon file with all sizes). Used when building the `.exe`. |
| `safevault.png`, `safevault_512.png` | The same icon as pictures (1024 and 512 pixels), for shortcuts, websites or social media. |
| `build_exe.bat` | Double-click on Windows to build `SafeVault.exe` with the icon. |
| `README.md` | This guide. |

Your background picture is already built into `safevault_ui.py`, so there is no separate image file to keep.

---

## 2. Install and run

1. Install **Python 3.9 or newer** from python.org. On Windows, tick **"Add Python to PATH"** in the installer.
2. Open a terminal in this folder and run:

   ```
   pip install PySide6 cryptography
   ```
3. Start the app:

   ```
   python safevault_ui.py
   ```

---

## 3. Make it a real app (icon and taskbar)

The app already has its own icon built in. Even when you start it with `python safevault_ui.py`, the window, the taskbar and Alt+Tab show the SafeVault shield instead of the Python logo.

To get a **normal Windows program** (`SafeVault.exe` with the icon, no terminal needed):

1. Keep these files together in one folder: `safevault_ui.py`, `password_manager.py`, `safevault.ico` and `build_exe.bat`.
2. **Double-click `build_exe.bat`.** It installs the build tools and creates the app. The first build takes a few minutes.
3. Your app is ready:
   - `dist\SafeVault.exe`: a single file you can copy anywhere.
4. Double-click `SafeVault.exe`. It opens with the shield icon in the taskbar.

**Pin it to the taskbar:** while the app is running, right-click its icon in the taskbar and choose **Pin to taskbar**.
**Desktop or Start menu shortcut:** right-click `SafeVault.exe`, choose **Send to > Desktop (create shortcut)**, or **Pin to Start**.

**Faster start:** a single-file app unpacks itself every time it opens, which takes a few seconds. Open `build_exe.bat` in Notepad and change `set MODE=--onefile` to `set MODE=--onedir`. You then get a folder `dist\SafeVault\` with `SafeVault.exe` inside; it starts faster, but you must keep the whole folder together.

**Manual command** (same as the script):

```
pip install pyinstaller PySide6 cryptography
python -m PyInstaller --noconfirm --clean --onefile --windowed --name SafeVault --icon safevault.ico --hidden-import PySide6.QtSvg safevault_ui.py
```

Your passwords and settings stay in the `.safevault` folder (see below), so rebuilding or moving the program never touches them.

**Changing the icon:** replace `safevault.ico` with your own `.ico` file and run `build_exe.bat` again. The icon you see inside the running window and taskbar is stored in the code (`ICON_B64`), so for the running app to match, tell me and I will embed the new one for you.

---

## 4. Where your data lives

Everything is in a hidden folder named `.safevault` inside your user folder, for example `C:\Users\YourName\.safevault`.

| File | Contents |
|---|---|
| `vault.dat` | Your main encrypted vault (used when the username box is empty). |
| `vault_<username>.dat` | One extra encrypted vault for each username you create. |
| `settings.json` | Your appearance choices: layout, blur, darkness, custom background. |
| `background.png` / `.jpg` ... | A copy of the background image you picked in Appearance. |
| `last_user.txt` | The last username you used, so the login screen remembers it. |

**Back up this folder** from time to time (copy it to a USB drive). To move to another computer, copy the same folder there.

---

## 5. Logging in and usernames

- **First start:** you create a master password (at least 8 characters) and confirm it.
- **Username box:** each username has its own separate encrypted vault, so two people can share one computer.
  - **Leave it empty** to open your original vault.
  - Typing a new name shows "Create a new vault for …", which makes a new, empty vault.
  - Typing an existing name shows "Welcome back, …".
- A wrong password makes the login card shake.
- The login page shows your background **sharp**. After you log in, the picture blurs smoothly and the panels glide in.
- **If you forget the master password, the data cannot be recovered.** There is no reset.

---

## 6. The four layouts

Choose one in **⚙ → Appearance… → Layout**. The window rearranges instantly and your choice is remembered.

### Classic
Three panels: a sidebar, the password list and the details.
- **Sidebar:** four filter tiles (All, Security, Websites, Notes) with live counts, then your categories.
- **Middle:** search box, the list, an item counter and the round **+** button.
- **Details:** the selected password with Show/Copy buttons, notes, its category, and an "Account Options" card (Copy Password, Open Website, Delete Entry).

### Table
A spreadsheet-style screen with a toolbar and filter chips.
- Columns: Site, Username, Category, Modified, and quick links **User / Password / Open / Edit**.
- Double-click a row to edit it. Right-click for more options.

### Spotlight
A single centered card built around one big search box. It is the fastest way to grab a password.
- Type to filter, press **↑ ↓** to move through the results, press **Enter** to copy the highlighted password.
- Each result also has **User / Password / Edit** links.

### Board
One column per category, plus an "Uncategorised" column.
- All columns share the window width. **Hover a column** and it opens wide while the others fold into slim icon strips.
- **Drag a card** onto another column to change its category (or use right-click → Move to category).
- Double-click a card to edit it.

---

## 7. Working with passwords

**Adding:** click the round **+** button. Fields: Site/App, Website URL, Username/Email, Password, Category and Notes.

**Password generator:** in the add/edit window click **Generate strong password**. It makes 18 random characters containing lowercase, uppercase, a digit and a symbol. **Show** reveals what you typed.

**Editing and deleting:** use **Edit** (or double-click an item). Delete is in the details card (Classic) or in the right-click menu.

**Copying:**
- **Password** copies it and the clipboard is **cleared automatically after 20 seconds**.
- **User** copies the username (it is not auto-cleared).
- A small floating message confirms every copy.

**Open site:** opens the saved website in your default browser. Only `http` and `https` addresses are opened.

**Modified date:** every add, edit, move or import stamps the date.

**Avatars:** the colored letter comes from the main part of the website name, so `accounts.google.com` shows a **G**.

---

## 8. Categories

New and existing vaults start with: **Social Media, Learning, Work, Shopping, Finance, Entertainment**.

- **Add:** **+ New** next to "Categories" in the Classic sidebar.
- **Rename or delete:** right-click a category in the Classic sidebar. Deleting keeps the passwords; they just become uncategorised.
- **Assign:** pick one in the add/edit window, use **Change** in the details card, use the right-click menu, or drag cards in Board.
- **Auto-sort:** **⚙ → Auto-sort into categories** sorts well-known sites by name (for example Netflix → Entertainment, GitHub → Work). It only touches passwords that have no category yet.

---

## 9. Search and filters

- **Search** matches the site name and the username.
- **Filters:**
  - **All:** everything.
  - **Security:** passwords shorter than 10 characters, **or** the same password used on more than one site.
  - **Websites:** entries that have a URL.
  - **Notes:** entries that have notes.
  - Any **category**.
- In Table and Spotlight the filters appear as a row of rounded chips (All, Security, then your categories).

---

## 10. Import from Chrome

1. In Chrome open `chrome://password-manager/settings` and choose **Export passwords**. Save the CSV file.
2. In SafeVault open **⚙ → Import Chrome CSV…** and pick that file.
3. Empty rows and duplicates are skipped, and you get a count of what was imported.
4. The app then offers to **delete the CSV**. Say yes: it contains your passwords in plain text.

After importing, consider removing the passwords from Chrome so it does not keep offering its own.

---

## 11. Change the master password

**⚙ → Change master password…** opens a glass window with three fields:

1. **Current password** (must be correct)
2. **New password** (at least 8 characters and different from the current one)
3. **Confirm new password**

**Show** reveals all three. A problem shows a message and shakes the window. On success the whole vault is re-encrypted with the new password.

---

## 12. Appearance settings (no coding needed)

Open **⚙ → Appearance…**. Changes apply live behind the window and are saved automatically.

| Setting | What it does |
|---|---|
| **Layout** | Classic, Table, Spotlight or Board. |
| **Choose image…** | Use your own background (PNG, JPG, WebP, BMP or SVG). The app keeps its own copy, so you can move the original. |
| **Use default** | Back to the built-in forest picture. |
| **Background blur inside the app** (0–100, default 60) | How blurred the picture is behind the panels once you are logged in. |
| **Glass blur** (0–100, default 60) | How strongly each panel frosts the picture behind it. 0 = clear glass. |
| **Darkness** (0–80, default 18) | Dims the picture so text is easier to read. |

The login page always shows the **sharp** picture.
To reset all appearance choices, close the app and delete `settings.json` from the `.safevault` folder.

If the app feels heavy on an older computer, lower the two blur sliders.

---

## 13. Security: how it protects you

- **Encryption:** your passwords are encrypted with **Fernet** (AES-128 with an integrity check) from the well-known `cryptography` library.
- **Key from your master password:** the key is derived with **scrypt** (a deliberately slow function that makes guessing very expensive). The master password itself is never stored.
- **Safe saving:** the vault is written to a temporary file first and then swapped in, so a crash cannot leave a half-written vault.
- **Auto-lock:** after **5 minutes** without using the app it locks and clears the passwords from the screen. **Lock** does the same instantly.
- **Clipboard:** copied passwords are removed from the clipboard after 20 seconds.
- **Offline:** the program makes no network connections.

---

## 14. Things you can change in the code

Open `safevault_ui.py` in any editor and use search (Ctrl+F) for the names below.

| I want to change… | Search for… |
|---|---|
| Main colors (text, buttons, accent, muted text) | `LIGHT, INK, ACCENT, MUTED, LINK` near the top |
| Avatar colors | `AVATARS` |
| Colors of the fallback background (used only if no image loads) | `BLOBS` |
| The look of buttons, inputs, menus, chips, tables | `QSS = """` (one block of style rules) |
| Panel roundness, tint and border | `class GlassPane`: `radius`, `tint`, `rim` |
| Auto-lock time | `lock_timer = QTimer(` (`5 * 60_000` = 5 minutes) |
| Clipboard clear time | `clip_timer = QTimer(` (`20_000` = 20 seconds) |
| Which websites Auto-sort recognises | `AUTO = {` |
| What counts as a "weak" password | `weak = lambda` (currently shorter than 10) |
| Minimum master password length | `len(p) < 8` (login) and `len(new) < 8` (change password) |
| Window start size | `self.resize(1180, 700)` |
| Board hover speed and slim width | `class BoardRow`: `duration=760`, `SLIM = 84` |
| Default blur values | `Backdrop.__init__` and `reload` (`blur`, `glass`, `dim`) |

In `password_manager.py`:

| I want to change… | Search for… |
|---|---|
| The starting categories | `DEFAULT_CATEGORIES` |
| Password generator length or allowed symbols | `def generate_password(length=18)` |
| Where the data folder is | `def vault_path()` |

After editing, just run `python safevault_ui.py` again. If something breaks, undo your last change.

---

## 15. Shortcuts and mouse actions

| Action | How |
|---|---|
| Copy the highlighted password (Spotlight) | **Enter** in the search box |
| Move through results (Spotlight) | **↑ / ↓** |
| Edit an entry | Double-click it |
| More options for an entry | Right-click it (Copy, Open, Move to category, Edit, Delete) |
| Rename or delete a category | Right-click it in the Classic sidebar |
| Move a card to another category | Drag it to another column in Board |
| Close a pop-up window | **Esc** |
| Move a pop-up window | Drag it by an empty area |
| Lock the vault | **Lock** button, or wait 5 minutes |

---

## 16. Troubleshooting

| Problem | Fix |
|---|---|
| `No module named PySide6` or `cryptography` | Run `pip install PySide6 cryptography` again. |
| `No module named password_manager` | Put `password_manager.py` in the same folder as `safevault_ui.py`. |
| "Wrong master password" | Check Caps Lock. Also check the **username** box: an empty username opens the original vault, a name opens that name's vault. |
| My passwords seem to be gone | You are probably in the wrong vault (see the username box above). Your files are still in `.safevault`. |
| Forgot the master password | It cannot be recovered. Restore an older backup of the `.safevault` folder if you have one. |
| The animation or scrolling feels slow | Lower **Background blur** and **Glass blur** in Appearance, or choose the Classic layout. |
| The picture looks soft | The built-in picture is 2048 pixels wide. On a very large screen, choose a bigger image in Appearance. |
| Text or colors look wrong after my edits | Undo the edit, or restore the original `safevault_ui.py`. |
| Windows says "Windows protected your PC" when opening the `.exe` | Normal for a program you built yourself (it has no paid publisher signature). Click **More info > Run anyway**. |
| Antivirus flags the new `.exe` | Programs made with PyInstaller are sometimes flagged by mistake. Build it yourself from the code in this folder and allow it. |
| The `.exe` shows an old or blank icon in Explorer | Windows caches icons. Rename the file once, or restart Explorer (or sign out and in). |
| The taskbar shows the Python icon | Make sure you are running the newest `safevault_ui.py`, then close and reopen the app. |
| `build_exe.bat` closes immediately or fails | Check that Python is installed and on PATH, that you are online for the first build, and that all four files are in one folder. |

---

## 17. Limits and honest notes

- The encryption uses standard, trusted building blocks, but **this program has not been professionally security-audited**. For your most critical accounts, a proven tool such as KeePassXC or Bitwarden is the safer choice.
- There is no sync between computers and no phone app. Copy the `.safevault` folder yourself.
- It does **not** fill passwords into websites automatically. A Chrome extension for that is a possible future step.
- If someone can use your computer while you are logged in and it has not locked yet, they can see your passwords. Lock the app when you step away.
- Every vault needs its own master password, and each username's vault is independent.

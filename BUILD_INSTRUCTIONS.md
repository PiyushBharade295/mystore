# MyStore — Build & Run on Windows PC

## What You Need on the Windows PC

- **Python 3.10, 3.11, or 3.12** installed  
  Download from: https://www.python.org/downloads/  
  ⚠️ During install, tick **"Add Python to PATH"**
- **Internet connection** (to download packages during build)

---

## Step 1 — Copy the Project

Copy the entire `fashionProjectCopy` folder to the Windows PC.  
You can use a USB drive, Google Drive, or any file transfer method.

---

## Step 2 — Build the Executable

1. Open the `fashionProjectCopy` folder
2. Double-click **`build.bat`**
3. A Command Prompt window will open and run automatically
4. Wait 3–5 minutes (it downloads and packages everything)
5. When you see **"BUILD SUCCESSFUL!"** it's done

---

## Step 3 — Run the App

The built app is at:
```
fashionProjectCopy\dist\MyStore\MyStore.exe
```

**To run:**
- Double-click `MyStore.exe`
- A console window opens (keep it open — it's the server)
- Your browser opens automatically at http://127.0.0.1:8000/
- To stop: close the console window

---

## Step 4 — Distribute to Other PCs (No Python Needed)

Copy the **entire `dist\MyStore\` folder** to any Windows PC.  
Just double-click `MyStore.exe` — no Python, no installation required.

> The database is stored at:
> `C:\Users\<YourName>\AppData\Roaming\MyStore\db.sqlite3`  
> First launch copies the bundled database there automatically.

---

## Admin Login

| Field    | Value              |
|----------|--------------------|
| URL      | http://127.0.0.1:8000/login/ |
| Username | `mystoreAdmin`     |
| Password | `@mystore123`      |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `'python' is not recognized` | Re-install Python and tick "Add to PATH" |
| Build fails with import error | Run `pip install -r requirements.txt` manually first |
| App opens but page is blank | Wait 3–4 seconds and refresh the browser |
| Port 8000 already in use | Close any other running servers; restart PC if needed |
| Email not working on new PC | Update `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` in `mystoreproject/settings.py` before building |

---

## Files Created by This Build

| File | Purpose |
|---|---|
| `launcher.py` | Entry point for the executable |
| `mystore.spec` | PyInstaller build configuration |
| `build.bat` | One-click Windows build script |
| `requirements.txt` | Python package list |
| `dist/MyStore/` | The final distributable app folder |

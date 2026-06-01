# LAI Electron Desktop App - Setup & First Run

## ✅ What Was Built

- **Electron wrapper** around your existing `index.html`
- **Python runtime launcher** that starts LAI before the app opens
- **GitHub Actions workflow** for building and releasing .exe files
- **One-click launcher** (`Open_LAI_Electron.cmd`) that does everything

## 📋 Prerequisites (One-Time Setup)

### 1. Install Node.js
- Download: https://nodejs.org/ (LTS version, 18+)
- Verify: Open PowerShell and run `node --version`
- Verify npm: Run `npm --version`

### 2. Verify Python
- You should already have Python installed
- Verify: Run `python --version` in PowerShell

## 🚀 First Run

### Option A: One-Click (Recommended)
1. Open PowerShell
2. Navigate to `c:\Users\admin\Desktop\lai`
3. Run:
   ```powershell
   .\Open_LAI_Electron.cmd
   ```

**What happens:**
- ✅ npm installs Electron + dependencies (first run only, ~2-3 min)
- ✅ Python runtime starts automatically
- ✅ Electron app launches with your dashboard UI
- ✅ Everything connects automatically

### Option B: Manual (For Development)
```powershell
cd c:\Users\admin\Desktop\lai\electron
npm install          # First run only
npm start            # Starts runtime + app
```

## 📱 Using the Desktop App

Once launched:
- **Same UI** as the browser version
- **F12** to open Developer Tools
- **Ctrl+R** to reload the dashboard
- **Ctrl+Shift+R** to hard refresh
- **Ctrl+Plus/Minus** to zoom in/out
- **F1** menu for more options

## 🔧 Next Steps After First Run

### 1. Test Runtime Connection
- Look for green "Runtime ready" badge in the dashboard
- Check that AI metrics update in real-time
- If red/offline: runtime may need more time to initialize

### 2. Customize App Icon (Optional)
- Replace `electron/assets/app.ico` with your own icon (256x256 or higher)
- Rebuild: `npm run build:win` (in electron folder)

### 3. Build Installer .exe (Optional)
```powershell
cd c:\Users\admin\Desktop\lai\electron
npm run build:win
# Creates: dist/LAI-1.0.0.exe (installer) + portable .exe
```

### 4. GitHub Release Automation (Optional)
To auto-build and release on GitHub:
1. Push code to GitHub repository
2. Create a tag: `git tag v1.0.0 && git push origin v1.0.0`
3. GitHub Actions builds + releases automatically
4. Users download .exe from Releases

## 🛠️ Troubleshooting

### App won't start
```powershell
# Check Node.js
node --version

# Check Python
python --version

# Test Python runtime alone
cd c:\Users\admin\Desktop\lai
python LAI/main.py
```

### Stuck on boot overlay
- Python runtime may be taking too long to start
- Open PowerShell and manually run: `python LAI/main.py`
- Wait 30 seconds, then reload the app (Ctrl+R)

### Dashboard shows "Runtime not reachable"
- Python runtime isn't listening on `127.0.0.1:8765`
- Check `LAI/config/settings.py` for correct port
- Restart the app

### npm install fails
```powershell
cd c:\Users\admin\Desktop\lai\electron
npm cache clean --force
npm install
```

## 📝 What Changed

**Your existing code:** ✅ Unchanged
- `index.html` — still the same
- `LAI/` folder — still the same
- `LAI/main.py` — still runs the same way

**New files:**
- `electron/main.js` — Electron entry point
- `electron/preload.js` — IPC communication
- `electron/package.json` — dependencies + build config
- `Open_LAI_Electron.cmd` — one-click launcher
- `.github/workflows/build-release.yml` — GitHub Actions

## ✨ Benefits Over Browser

✅ Native Windows app feel  
✅ Better stability (Electron handles memory, crashes)  
✅ Native file dialogs, system tray, notifications (future)  
✅ Same code can deploy as web later  
✅ Auto-updates via GitHub Releases  
✅ No browser tab needed  

## 🎯 Ready?

Run this to start:
```powershell
cd c:\Users\admin\Desktop\lai
.\Open_LAI_Electron.cmd
```

The app should launch in ~10 seconds on first run (npm install), then 2-3 seconds after.

**Questions?** Check the logs in the PowerShell window—they'll show where it's stuck.

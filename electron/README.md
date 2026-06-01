# LAI Desktop Application (Electron)

Native Windows desktop application for LAI - Autonomous AI with integrated runtime.

## Quick Start

### One-Click Launch

From the project root (`c:\Users\admin\Desktop\lai\`):

```bash
Open_LAI_Electron.cmd
```

This will:
1. Install Node.js dependencies (if first run)
2. Start the Python LAI runtime
3. Launch the Electron desktop app

### Manual Development

```bash
cd electron
npm install
npm start
```

## Features

- **Native Desktop App** — Windows executable with native APIs
- **One-Click Launch** — Single command starts runtime + UI
- **Auto-Updates** — GitHub Actions builds and releases .exe
- **Live Development** — Change `index.html`, reload in Electron
- **Full Python Integration** — Runtime stays as-is, accessed via HTTP

## Build & Release

### Build Locally

```bash
cd electron
npm run build:win
```

Output: `electron/dist/LAI-x.x.x.exe` (installer) and portable .exe

### Release on GitHub

1. Tag a commit:
   ```bash
   git tag v1.0.0
   git push origin v1.0.0
   ```

2. GitHub Actions automatically:
   - Builds the .exe
   - Creates GitHub Release
   - Uploads binaries

## Project Structure

```
lai/
├── electron/
│   ├── main.js          (Electron entry point)
│   ├── preload.js       (IPC bridge)
│   ├── package.json     (deps + build config)
│   └── assets/          (icons, resources)
├── index.html           (UI - unchanged)
├── LAI/                 (Python runtime - unchanged)
└── Open_LAI_Electron.cmd (one-click launcher)
```

## Troubleshooting

### App won't start

- Ensure Python is installed: `python --version`
- Ensure Node.js is installed: `node --version`
- Check that LAI runtime starts: `python LAI/main.py`

### UI not loading

- Check that `index.html` exists at project root
- Verify Python runtime is running on `127.0.0.1:8765`
- Open DevTools: F12

### Build fails

- Ensure `electron-builder` is installed: `npm install -g electron-builder`
- Clear cache: `rm -r node_modules dist`, then `npm install`

## Development

### Adding Native Features

Use Electron APIs in `main.js`:
- File dialogs
- Window management
- System tray
- Native menus
- IPC (preload.js)

### Updating index.html

1. Edit `../index.html`
2. Reload in Electron: `Ctrl+R`
3. No rebuild needed

### Testing

```bash
npm start      # Run app
npm run dev    # Run with DevTools open
```

## GitHub Actions

### Build Workflow

Triggers on tag push (e.g., `v1.0.0`):
- Installs dependencies
- Builds Windows app
- Creates GitHub Release
- Uploads .exe files

### Configuration

Edit `.github/workflows/build-release.yml`:
- Change Node/Python versions
- Modify build targets
- Update release settings

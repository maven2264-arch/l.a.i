const { app, BrowserWindow, Menu, ipcMain } = require('electron');
const path = require('path');
const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');

let mainWindow;
let pythonProcess;
let runtimeStdoutStream = null;
let runtimeStderrStream = null;
let restartAttempts = 0;
const MAX_RESTARTS = 2;

// Detect if running in dev or production
const isDev = process.env.NODE_ENV === 'development';
const runtimeUrl = 'http://127.0.0.1:8765/state?profile=lai';

// Disable GPU features that can cause renderer crashes on some systems
try {
  app.commandLine.appendSwitch('disable-gpu');
  app.commandLine.appendSwitch('disable-gpu-compositing');
} catch (e) {
  // safe to ignore if commandLine isn't available yet
}

// Path to index.html - one level up from electron folder
const indexHtmlPath = path.join(__dirname, '..', 'index.html');
const pythonRuntimePath = path.join(__dirname, '..', 'LAI', 'main.py');

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1600,
    height: 1000,
    minWidth: 1200,
    minHeight: 800,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true,
      enableRemoteModule: false
    },
    icon: path.join(__dirname, 'assets', 'app.ico'),
    show: false
  });

  // Load index.html
  mainWindow.loadFile(indexHtmlPath);

  // Show window when ready
  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
    if (isDev) mainWindow.webContents.openDevTools();
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
    // Kill Python runtime on app close
    if (pythonProcess) {
      pythonProcess.kill();
    }
  });

  createMenu();
}

function createMenu() {
  const template = [
    {
      label: 'LAI',
      submenu: [
        { label: 'About LAI', role: 'about' },
        { type: 'separator' },
        { label: 'Exit', accelerator: 'CmdOrCtrl+Q', click: () => app.quit() }
      ]
    },
    {
      label: 'View',
      submenu: [
        { label: 'Reload', accelerator: 'CmdOrCtrl+R', click: () => mainWindow.reload() },
        { label: 'Force Reload', accelerator: 'CmdOrCtrl+Shift+R', click: () => mainWindow.webContents.reloadIgnoringCache() },
        { label: 'Toggle Developer Tools', accelerator: 'F12', click: () => mainWindow.webContents.toggleDevTools() },
        { type: 'separator' },
        { label: 'Zoom In', accelerator: 'CmdOrCtrl+Plus', click: () => mainWindow.webContents.zoomFactor += 0.1 },
        { label: 'Zoom Out', accelerator: 'CmdOrCtrl+Minus', click: () => mainWindow.webContents.zoomFactor -= 0.1 },
        { label: 'Reset Zoom', accelerator: 'CmdOrCtrl+0', click: () => mainWindow.webContents.zoomFactor = 1 }
      ]
    }
  ];

  const menu = Menu.buildFromTemplate(template);
  Menu.setApplicationMenu(menu);
}

function startPythonRuntime() {
  try {
    // Spawn Python process running LAI/main.py
    const env = process.env;
    env.PYTHONPATH = path.join(__dirname, '..');
    
    pythonProcess = spawn('python', [pythonRuntimePath], {
      detached: false,
      stdio: ['ignore', 'pipe', 'pipe'],
      cwd: path.join(__dirname, '..'),
      env: env
    });

    pythonProcess.stdout.on('data', (data) => {
      const text = String(data);
      console.log(`[LAI Runtime] ${text}`);
      if (runtimeStdoutStream) runtimeStdoutStream.write(text);
    });

    pythonProcess.stderr.on('data', (data) => {
      const text = String(data);
      console.log(`[LAI Runtime-ERR] ${text}`);
      if (runtimeStderrStream) runtimeStderrStream.write(text);
    });

    pythonProcess.on('error', (err) => {
      console.error('Failed to start Python runtime:', err);
    });

    pythonProcess.on('close', (code) => {
      console.log(`Python runtime exited with code ${code}`);
      if (runtimeStdoutStream) {
        runtimeStdoutStream.end();
        runtimeStdoutStream = null;
      }
      if (runtimeStderrStream) {
        runtimeStderrStream.end();
        runtimeStderrStream = null;
      }
      // Attempt a limited number of automatic restarts for resiliency
      if (restartAttempts < MAX_RESTARTS) {
        restartAttempts += 1;
        console.warn(`Attempting runtime restart (${restartAttempts}/${MAX_RESTARTS}) after unexpected exit.`);
        setTimeout(() => {
          startPythonRuntime();
        }, 1500 * restartAttempts);
      } else {
        console.error('Maximum runtime restart attempts reached. Not restarting automatically.');
      }
    });

    // Open rotating log files in project root
    try {
      const root = path.join(__dirname, '..');
      const outPath = path.join(root, 'lai_runtime.log');
      const errPath = path.join(root, 'lai_runtime_err.log');
      runtimeStdoutStream = fs.createWriteStream(outPath, { flags: 'a' });
      runtimeStderrStream = fs.createWriteStream(errPath, { flags: 'a' });
      runtimeStdoutStream.write(`\n---- START ${new Date().toISOString()} PID:${pythonProcess.pid} ----\n`);
      runtimeStderrStream.write(`\n---- START ${new Date().toISOString()} PID:${pythonProcess.pid} ----\n`);
    } catch (e) {
      console.warn('Could not open runtime log files:', e);
    }

    console.log('Python runtime started (PID: ' + pythonProcess.pid + ')');
  } catch (err) {
    console.error('Error starting Python runtime:', err);
  }
}

// IPC Handlers
ipcMain.handle('get-runtime-status', async () => {
  return {
    pythonProcessRunning: pythonProcess && !pythonProcess.killed,
    pythonPid: pythonProcess ? pythonProcess.pid : null
  };
});

ipcMain.handle('get-app-version', async () => {
  return app.getVersion();
});

// App lifecycle
function checkRuntimeReady(timeoutMs = 1000) {
  return new Promise((resolve) => {
    const req = http.get(runtimeUrl, { timeout: timeoutMs }, (res) => {
      res.resume();
      resolve(res.statusCode === 200);
    });

    req.on('error', () => resolve(false));
    req.on('timeout', () => {
      req.destroy();
      resolve(false);
    });
  });
}

async function waitForRuntimeReady(attempts = 15, intervalMs = 2000) {
  for (let i = 0; i < attempts; i += 1) {
    const ready = await checkRuntimeReady(1000);
    if (ready) {
      console.log(`Runtime ready after ${i + 1} attempt(s)`);
      return true;
    }
    console.log(`Runtime not ready yet (attempt ${i + 1}/${attempts})`);
    await new Promise((resolve) => setTimeout(resolve, intervalMs));
  }
  return checkRuntimeReady(1500);
}

app.on('ready', async () => {
  startPythonRuntime();
  const ready = await waitForRuntimeReady();
  if (!ready) {
    console.warn('LAI runtime did not become ready in time; opening the app anyway. The dashboard will retry on its own.');
  }
  createWindow();
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('activate', () => {
  if (mainWindow === null) {
    createWindow();
  }
});

// Handle app quit cleanup
app.on('quit', () => {
  if (pythonProcess && !pythonProcess.killed) {
    pythonProcess.kill();
  }
});

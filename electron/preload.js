const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electron', {
  getRuntimeStatus: () => ipcRenderer.invoke('get-runtime-status'),
  getAppVersion: () => ipcRenderer.invoke('get-app-version'),
  isDev: process.env.NODE_ENV === 'development'
});

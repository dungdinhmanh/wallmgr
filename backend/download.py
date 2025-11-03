"""
Concurrent download manager
"""

import requests
from pathlib import Path
from PySide6.QtCore import QObject, Signal, Slot, QThread


class DownloadThread(QThread):
    """Background thread for downloading files"""
    
    progressChanged = Signal(int)  # percentage
    completed = Signal(str)  # filepath
    failed = Signal(str)  # error message
    
    def __init__(self, url: str, save_path: str):
        super().__init__()
        self.url = url
        self.save_path = save_path
    
    def run(self):
        """Execute download"""
        try:
            response = requests.get(self.url, stream=True, timeout=30)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            
            Path(self.save_path).parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        
                        if total_size > 0:
                            progress = int((downloaded / total_size) * 100)
                            self.progressChanged.emit(progress)
            
            self.completed.emit(self.save_path)
            
        except Exception as e:
            self.failed.emit(str(e))


class DownloadManager(QObject):
    """Manages concurrent downloads"""
    
    downloadStarted = Signal(str)  # url
    downloadProgress = Signal(str, int)  # url, percentage
    downloadCompleted = Signal(str, str)  # url, filepath
    downloadFailed = Signal(str, str)  # url, error
    
    def __init__(self, download_folder: str, max_concurrent: int = 3):
        super().__init__()
        self._download_folder = Path(download_folder)
        self._max_concurrent = max_concurrent
        self._active_downloads = {}
        self._queue = []
    
    @Slot(str, str)
    def download(self, url: str, filename: str = None):
        """Queue a download"""
        if not filename:
            filename = url.split('/')[-1]
        
        save_path = str(self._download_folder / filename)
        
        # Start download if slot available
        if len(self._active_downloads) < self._max_concurrent:
            self._start_download(url, save_path)
        else:
            self._queue.append((url, save_path))
    
    def _start_download(self, url: str, save_path: str):
        """Start a download thread"""
        thread = DownloadThread(url, save_path)
        
        thread.progressChanged.connect(lambda p: self.downloadProgress.emit(url, p))
        thread.completed.connect(lambda path: self._on_completed(url, path))
        thread.failed.connect(lambda err: self._on_failed(url, err))
        
        self._active_downloads[url] = thread
        self.downloadStarted.emit(url)
        thread.start()
    
    def _on_completed(self, url: str, filepath: str):
        """Handle download completion"""
        if url in self._active_downloads:
            del self._active_downloads[url]
        
        self.downloadCompleted.emit(url, filepath)
        self._process_queue()
    
    def _on_failed(self, url: str, error: str):
        """Handle download failure"""
        if url in self._active_downloads:
            del self._active_downloads[url]
        
        self.downloadFailed.emit(url, error)
        self._process_queue()
    
    def _process_queue(self):
        """Process next item in queue"""
        if self._queue and len(self._active_downloads) < self._max_concurrent:
            url, save_path = self._queue.pop(0)
            self._start_download(url, save_path)
    
    @Slot(int)
    def setMaxConcurrent(self, value: int):
        """Set maximum concurrent downloads"""
        if 1 <= value <= 10:
            self._max_concurrent = value

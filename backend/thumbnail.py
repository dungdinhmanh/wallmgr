"""
Thumbnail generator with caching system
"""

import hashlib
from pathlib import Path
from PIL import Image
from PySide6.QtCore import QObject, Signal, Slot, QThread, QRunnable, QThreadPool


class ThumbnailTask(QRunnable):
    """Runnable task for generating thumbnails"""
    
    def __init__(self, source_path: str, cache_dir: Path, size: tuple, callback):
        super().__init__()
        self.source_path = source_path
        self.cache_dir = cache_dir
        self.size = size
        self.callback = callback
    
    def run(self):
        """Generate thumbnail"""
        try:
            # Generate hash-based filename
            hash_name = hashlib.md5(self.source_path.encode()).hexdigest()
            cache_path = self.cache_dir / f"{hash_name}.jpg"
            
            # Check if already cached
            if cache_path.exists():
                self.callback(str(cache_path), None)
                return
            
            # Generate thumbnail
            with Image.open(self.source_path) as img:
                img.thumbnail(self.size, Image.Resampling.LANCZOS)
                
                # Convert to RGB if necessary
                if img.mode in ('RGBA', 'LA', 'P'):
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                    img = background
                
                # Save thumbnail
                self.cache_dir.mkdir(parents=True, exist_ok=True)
                img.save(cache_path, 'JPEG', quality=85, optimize=True)
                
                self.callback(str(cache_path), None)
        
        except Exception as e:
            self.callback(None, str(e))


class ThumbnailGenerator(QObject):
    """Manages thumbnail generation and caching"""
    
    thumbnailGenerated = Signal(str, str)  # source_path, thumbnail_path
    errorOccurred = Signal(str, str)  # source_path, error_message
    
    def __init__(self, cache_dir: str):
        super().__init__()
        self._cache_dir = Path(cache_dir)
        self._cache_dir.mkdir(parents=True, exist_ok=True)
        self._thread_pool = QThreadPool.globalInstance()
        self._thread_pool.setMaxThreadCount(4)
        self._thumbnail_size = (256, 256)
    
    @Slot(str)
    def generateThumbnail(self, source_path: str):
        """Generate thumbnail for image (async)"""
        def callback(thumbnail_path, error):
            if error:
                self.errorOccurred.emit(source_path, error)
            elif thumbnail_path:
                self.thumbnailGenerated.emit(source_path, thumbnail_path)
        
        task = ThumbnailTask(source_path, self._cache_dir, 
                            self._thumbnail_size, callback)
        self._thread_pool.start(task)
    
    @Slot(str, result=str)
    def getThumbnailPath(self, source_path: str) -> str:
        """Get cached thumbnail path (sync)"""
        hash_name = hashlib.md5(source_path.encode()).hexdigest()
        cache_path = self._cache_dir / f"{hash_name}.jpg"
        
        if cache_path.exists():
            return str(cache_path)
        
        return source_path  # Return original if no thumbnail
    
    @Slot()
    def clearCache(self):
        """Clear all cached thumbnails"""
        for file in self._cache_dir.glob('*.jpg'):
            try:
                file.unlink()
            except Exception as e:
                print(f"Error deleting {file}: {e}")

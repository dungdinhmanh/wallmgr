"""
Backend package for wallmgr
"""

from .config import ConfigManager
from .wallpaper import WallpaperSetter
from .thumbnail import ThumbnailGenerator
from .download import DownloadManager
from .booru import BooruClient
from .image_provider import WallmgrImageProvider

__all__ = [
    'ConfigManager',
    'WallpaperSetter', 
    'ThumbnailGenerator',
    'DownloadManager',
    'BooruClient',
    'WallmgrImageProvider'
]

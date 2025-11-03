#!/usr/bin/env python3
"""
wallmgr - Modern wallpaper manager for Linux
Main application entry point
"""

import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from RinUI import RinUIWindow

from backend import (
    ConfigManager,
    WallpaperSetter,
    ThumbnailGenerator,
    DownloadManager,
    BooruClient,
    WallmgrImageProvider
)


def main():
    """Initialize and run the application"""
    
    # Create Qt application
    app = QApplication(sys.argv)
    app.setApplicationName("wallmgr")
    app.setOrganizationName("wallmgr")
    
    # Initialize backend managers
    config = ConfigManager()
    wallpaper_setter = WallpaperSetter()
    thumbnail_gen = ThumbnailGenerator(config.cacheFolder)
    download_mgr = DownloadManager(config.downloadFolder, config.concurrentDownloads)
    booru_client = BooruClient()
    
    # Update download manager when config changes
    config.configChanged.connect(
        lambda: download_mgr.setMaxConcurrent(config.concurrentDownloads)
    )
    
    # Create RinUI window
    window = RinUIWindow()
    
    # Register image provider for optimized thumbnail loading
    image_provider = WallmgrImageProvider(thumbnail_gen)
    window.engine.addImageProvider("wallmgr", image_provider)
    
    # Register backend objects as context properties
    window.engine.rootContext().setContextProperty("config", config)
    window.engine.rootContext().setContextProperty("wallpaperSetter", wallpaper_setter)
    window.engine.rootContext().setContextProperty("thumbnailGen", thumbnail_gen)
    window.engine.rootContext().setContextProperty("downloadMgr", download_mgr)
    window.engine.rootContext().setContextProperty("booruClient", booru_client)
    
    # Load main QML file
    qml_file = Path(__file__).parent / "ui" / "main.qml"
    window.load(qml_file)
    
    # Run application event loop
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())

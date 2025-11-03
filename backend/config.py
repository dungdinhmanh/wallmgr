"""
Configuration manager for wallmgr
"""

import json
import os
from pathlib import Path
from typing import Any, Dict
from PySide6.QtCore import QObject, Signal, Slot, Property


class ConfigManager(QObject):
    """Manages application configuration with JSON persistence"""
    
    configChanged = Signal()
    
    def __init__(self):
        super().__init__()
        self._config_dir = Path.home() / '.config' / 'wallmgr'
        self._config_file = self._config_dir / 'config.json'
        self._config = self._load_defaults()
        self._load_config()
    
    def _load_defaults(self) -> Dict[str, Any]:
        """Load default configuration"""
        return {
            'download_folder': str(Path.home() / 'Pictures' / 'Wallpapers'),
            'cache_folder': str(Path.home() / '.cache' / 'wallmgr' / 'thumbnails'),
            'concurrent_downloads': 3,
            'last_folder': str(Path.home() / 'Pictures'),
            'wallpaper_style': 'Zoomed',
            'apply_all_workspaces': True,
            'auto_change_enabled': False,
            'auto_change_interval': 30,
            'auto_change_random': False,
            'current_booru_provider': 'yandere',
            'allow_nsfw': False,
            'booru_limit': 20
        }
    
    def _load_config(self):
        """Load configuration from file"""
        if self._config_file.exists():
            try:
                with open(self._config_file, 'r') as f:
                    loaded = json.load(f)
                    self._config.update(loaded)
                    print(f"Config loaded. last_folder = {self._config.get('last_folder')}")
            except Exception as e:
                print(f"Error loading config: {e}")
    
    @Slot()
    def save_config(self):
        """Save configuration to file"""
        try:
            self._config_dir.mkdir(parents=True, exist_ok=True)
            with open(self._config_file, 'w') as f:
                json.dump(self._config, f, indent=2)
            self.configChanged.emit()
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def get(self, key: str, default=None):
        """Get configuration value"""
        return self._config.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set configuration value"""
        self._config[key] = value
        self.save_config()
    
    # Property getters/setters for QML
    @Property(str, notify=configChanged)
    def downloadFolder(self) -> str:
        return self._config['download_folder']
    
    @downloadFolder.setter
    def downloadFolder(self, value: str):
        self.set('download_folder', value)
    
    @Property(str, notify=configChanged)
    def cacheFolder(self) -> str:
        return self._config['cache_folder']
    
    @cacheFolder.setter
    def cacheFolder(self, value: str):
        self.set('cache_folder', value)
    
    @Property(int, notify=configChanged)
    def concurrentDownloads(self) -> int:
        return self._config['concurrent_downloads']
    
    @concurrentDownloads.setter
    def concurrentDownloads(self, value):
        if 1 <= value <= 10:
            self.set('concurrent_downloads', value)
    
    @Property(str, notify=configChanged)
    def lastFolder(self):
        return self._config['last_folder']
    
    @lastFolder.setter
    def lastFolder(self, value):
        self.set('last_folder', value)
    
    @Property(str, notify=configChanged)
    def wallpaperStyle(self):
        return self._config['wallpaper_style']
    
    @wallpaperStyle.setter
    def wallpaperStyle(self, value):
        self.set('wallpaper_style', value)
    
    @Property(bool, notify=configChanged)
    def applyAllWorkspaces(self):
        return self._config['apply_all_workspaces']
    
    @applyAllWorkspaces.setter
    def applyAllWorkspaces(self, value):
        self.set('apply_all_workspaces', value)
    
    @Property(bool, notify=configChanged)
    def autoChangeEnabled(self):
        return self._config['auto_change_enabled']
    
    @autoChangeEnabled.setter
    def autoChangeEnabled(self, value):
        self.set('auto_change_enabled', value)
    
    @Property(int, notify=configChanged)
    def autoChangeInterval(self):
        return self._config['auto_change_interval']
    
    @autoChangeInterval.setter
    def autoChangeInterval(self, value):
        self.set('auto_change_interval', value)
    
    @Property(bool, notify=configChanged)
    def autoChangeRandom(self):
        return self._config['auto_change_random']
    
    @autoChangeRandom.setter
    def autoChangeRandom(self, value):
        self.set('auto_change_random', value)

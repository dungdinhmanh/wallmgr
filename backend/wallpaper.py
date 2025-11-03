"""
Wallpaper setter with universal DE/WM support
"""

import os
import subprocess
from pathlib import Path
from PySide6.QtCore import QObject, Signal, Slot, Property


class WallpaperSetter(QObject):
    """Universal wallpaper setter for all DE/WM"""
    
    wallpaperChanged = Signal(str)
    errorOccurred = Signal(str)
    
    def __init__(self):
        super().__init__()
        self._current_wallpaper = ""
        self._backend = self._detect_backend()
    
    def _detect_backend(self) -> str:
        """Auto-detect desktop environment/window manager"""
        # Check environment variables
        desktop = os.environ.get('XDG_CURRENT_DESKTOP', '').lower()
        # session = os.environ.get('DESKTOP_SESSION', '').lower()  # Not used currently
        
        # Hyprland check
        if 'hyprland' in desktop or self._command_exists('hyprctl'):
            return 'hyprland'
        
        # Sway check  
        if 'sway' in desktop or self._command_exists('swaymsg'):
            return 'sway'
        
        # GNOME check
        if 'gnome' in desktop and self._command_exists('gsettings'):
            return 'gnome'
        
        # KDE Plasma check
        if 'kde' in desktop or 'plasma' in desktop:
            if self._command_exists('qdbus'):
                return 'kde'
        
        # XFCE check
        if 'xfce' in desktop and self._command_exists('xfconf-query'):
            return 'xfce'
        
        # Fallback to feh/nitrogen
        if self._command_exists('feh'):
            return 'feh'
        if self._command_exists('nitrogen'):
            return 'nitrogen'
        
        return 'none'
    
    def _command_exists(self, cmd: str) -> bool:
        """Check if command exists in PATH"""
        try:
            # Use 'which' on Unix-like systems, 'where' on Windows
            check_cmd = 'where' if os.name == 'nt' else 'which'
            return subprocess.run([check_cmd, cmd], 
                                capture_output=True).returncode == 0
        except FileNotFoundError:
            return False
    
    def _style_to_feh_option(self, style: str) -> str:
        """Convert style to feh option"""
        mapping = {
            'Zoomed': '--bg-scale',
            'Centered': '--bg-center',
            'Scaled': '--bg-fill',
            'Stretched': '--bg-fill',
            'Tiled': '--bg-tile'
        }
        return mapping.get(style, '--bg-scale')
    
    def _style_to_nitrogen_option(self, style: str) -> str:
        """Convert style to nitrogen option"""
        mapping = {
            'Zoomed': '--set-zoom-fill',
            'Centered': '--set-centered',
            'Scaled': '--set-scaled',
            'Stretched': '--set-scaled',
            'Tiled': '--set-tiled'
        }
        return mapping.get(style, '--set-zoom-fill')
    
    def _style_to_sway_option(self, style: str) -> str:
        """Convert style to sway/hyprland option"""
        mapping = {
            'Zoomed': 'fill',
            'Centered': 'center',
            'Scaled': 'fit',
            'Stretched': 'stretch',
            'Tiled': 'tile'
        }
        return mapping.get(style, 'fill')
    
    @Slot(str, str, result=bool)
    def setWallpaper(self, path: str, style: str = 'Zoomed') -> bool:
        """Set wallpaper using detected backend"""
        if not Path(path).exists():
            self.errorOccurred.emit(f"File not found: {path}")
            return False
        
        try:
            if self._backend == 'hyprland':
                return self._set_hyprland(path, style)
            elif self._backend == 'sway':
                return self._set_sway(path, style)
            elif self._backend == 'gnome':
                return self._set_gnome(path, style)
            elif self._backend == 'kde':
                return self._set_kde(path, style)
            elif self._backend == 'xfce':
                return self._set_xfce(path, style)
            elif self._backend == 'feh':
                return self._set_feh(path, style)
            elif self._backend == 'nitrogen':
                return self._set_nitrogen(path, style)
            else:
                self.errorOccurred.emit("No supported wallpaper backend found")
                return False
        except Exception as e:
            self.errorOccurred.emit(f"Error setting wallpaper: {e}")
            return False
    
    def _set_hyprland(self, path: str, style: str) -> bool:
        """Set wallpaper for Hyprland using hyprpaper"""
        try:
            # Preload wallpaper
            subprocess.run(['hyprctl', 'hyprpaper', 'preload', path], 
                         check=True, capture_output=True)
            
            # Set wallpaper for all monitors
            monitors_output = subprocess.run(['hyprctl', 'monitors', '-j'],
                                           capture_output=True, text=True, check=True)
            
            import json
            monitors = json.loads(monitors_output.stdout)
            
            for monitor in monitors:
                monitor_name = monitor.get('name', 'eDP-1')
                subprocess.run(['hyprctl', 'hyprpaper', 'wallpaper', 
                              f'{monitor_name},{path}'], check=True)
            
            self._current_wallpaper = path
            self.wallpaperChanged.emit(path)
            return True
        except subprocess.CalledProcessError:
            # Fallback to feh
            return self._set_feh(path, style)
    
    def _set_sway(self, path: str, style: str) -> bool:
        """Set wallpaper for Sway"""
        option = self._style_to_sway_option(style)
        subprocess.run(['swaymsg', 'output', '*', 'bg', path, option], check=True)
        self._current_wallpaper = path
        self.wallpaperChanged.emit(path)
        return True
    
    def _set_gnome(self, path: str, style: str) -> bool:
        """Set wallpaper for GNOME"""
        subprocess.run(['gsettings', 'set', 
                       'org.gnome.desktop.background', 'picture-uri',
                       f'file://{path}'], check=True)
        subprocess.run(['gsettings', 'set',
                       'org.gnome.desktop.background', 'picture-uri-dark',
                       f'file://{path}'], check=True)
        self._current_wallpaper = path
        self.wallpaperChanged.emit(path)
        return True
    
    def _set_kde(self, path: str, style: str) -> bool:
        """Set wallpaper for KDE Plasma"""
        script = f"""
        var allDesktops = desktops();
        for (i=0; i<allDesktops.length; i++) {{
            d = allDesktops[i];
            d.wallpaperPlugin = "org.kde.image";
            d.currentConfigGroup = Array("Wallpaper", "org.kde.image", "General");
            d.writeConfig("Image", "file://{path}");
        }}
        """
        subprocess.run(['qdbus', 'org.kde.plasmashell', '/PlasmaShell',
                       'org.kde.PlasmaShell.evaluateScript', script], check=True)
        self._current_wallpaper = path
        self.wallpaperChanged.emit(path)
        return True
    
    def _set_xfce(self, path: str, style: str) -> bool:
        """Set wallpaper for XFCE"""
        # Get list of monitors/workspaces
        props_output = subprocess.run(
            ['xfconf-query', '-c', 'xfce4-desktop', '-l'],
            capture_output=True, text=True, check=True
        )
        
        # Set wallpaper for all monitors
        for line in props_output.stdout.split('\n'):
            if 'last-image' in line or 'image-path' in line:
                subprocess.run(['xfconf-query', '-c', 'xfce4-desktop',
                              '-p', line.strip(), '-s', path])
        
        self._current_wallpaper = path
        self.wallpaperChanged.emit(path)
        return True
    
    def _set_feh(self, path: str, style: str) -> bool:
        """Set wallpaper using feh"""
        option = self._style_to_feh_option(style)
        subprocess.run(['feh', option, path], check=True)
        self._current_wallpaper = path
        self.wallpaperChanged.emit(path)
        return True
    
    def _set_nitrogen(self, path: str, style: str) -> bool:
        """Set wallpaper using nitrogen"""
        option = self._style_to_nitrogen_option(style)
        subprocess.run(['nitrogen', option, path], check=True)
        self._current_wallpaper = path
        self.wallpaperChanged.emit(path)
        return True
    
    @Property(str, notify=wallpaperChanged)
    def currentWallpaper(self):
        return self._current_wallpaper
    
    @Property(str)
    def detectedBackend(self):
        return self._backend

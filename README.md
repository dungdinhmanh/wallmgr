# wallmgr

A modern wallpaper manager for Linux with Python + PySide6 + QML.

## Features

- **Local Tab**: Browse and set wallpapers from local folders (XFCE-style)
- **Online Tab**: Search and download wallpapers from 6 Booru sites
- **Universal DE/WM Support**: Works with feh, nitrogen, GNOME, XFCE, KDE, Sway, Hyprland, and more

### Supported Wallpaper Backends

- **feh** - i3, bspwm, awesome, etc.
- **nitrogen** - openbox
- **gsettings** - GNOME
- **xfconf-query** - XFCE
- **qdbus** - KDE Plasma
- **swaymsg** - Sway
- **hyprpaper** - Hyprland

### Supported Booru Sites

1. yande.re - All-rounder, good quality
2. Konachan - Desktop wallpapers
3. Zerochan - Clean, no NSFW
4. Danbooru - Popular, best quantity
5. Gelbooru - Large quantity
6. waifu.im - Waifus only

## Installation

### Debian/Ubuntu

```bash
# Install system dependencies
sudo apt install python3 python3-pip python3-pyside6.qtcore \
  python3-pyside6.qtgui python3-pyside6.qtqml python3-pyside6.qtquick

# Install Python dependencies
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

## Configuration

Settings are stored in `~/.config/wallmgr/config.json`

Default locations:
- Download folder: `~/Pictures/Wallpapers`
- Thumbnail cache: `~/.cache/wallmgr/thumbnails`

## License

MIT License

# Tag Autocomplete Feature

## Overview
Real-time tag autocomplete for booru search, inspired by quickshell's implementation.

## Features

### ✨ Smart Autocomplete
- **Debounced search** (250ms delay) - prevents API spam
- **Last word detection** - only searches the word you're currently typing
- **Minimum 2 characters** - activates after typing at least 2 chars
- **Top 10 suggestions** - shows most relevant tags
- **Tag count display** - shows popularity (e.g., "miku (12,345)")

### ⌨️ Keyboard Navigation
- **Tab** - Accept selected suggestion
- **Up/Down arrows** - Navigate through suggestions
- **Enter** - Search with current tags
- **Esc** - Close suggestions

### 🖱️ Mouse Support
- **Click** - Accept suggestion
- **Hover** - Highlight suggestion

## Supported Providers
- ✅ **yandere** - Full tag autocomplete
- ✅ **konachan** - Full tag autocomplete  
- ✅ **danbooru** - Full tag autocomplete

## Usage Example

1. Select a provider (e.g., "yandere")
2. Start typing in Tags field: `hats mik`
3. Autocomplete appears with suggestions:
   ```
   hatsune_miku (123,456)  miku (45,678)  mikudayo (1,234)
   ```
4. Press **Tab** or **Click** to accept
5. Continue typing next tag: `hatsune_miku twintails bl`
6. New suggestions appear:
   ```
   blue_hair (98,765)  blonde_hair (54,321)  blue_eyes (87,654)
   ```

## Implementation Details

### Backend (`backend/booru.py`)
```python
# Signal for tag suggestions
tagSuggestions = Signal(str, list)  # (query, suggestions)

# Async tag search
@Slot(str, str)
def triggerTagSearch(self, provider: str, query: str):
    # Runs in background thread
    # Fetches tags from API
    # Emits tagSuggestions signal
```

### Frontend (`ui/OnlineTab.qml`)
```qml
// Debounce timer
Timer {
    interval: 250
    onTriggered: {
        var words = text.split(/\s+/)
        booruClient.triggerTagSearch(provider, words[words.length - 1])
    }
}

// Suggestions UI
Flow {
    visible: tagSuggestions.length > 0
    Repeater {
        model: tagSuggestions
        Button {
            text: modelData.name + " (" + modelData.count + ")"
            highlighted: isSelected
            onClicked: acceptSuggestion()
        }
    }
}
```

## API Endpoints Used

**yandere/konachan:**
```
GET /tag.json?name={query}*&order=count&limit=10
```

**danbooru:**
```
GET /tags.json?search[name_matches]={query}*&search[order]=count&limit=10
```

## Credits
Inspired by [quickshell](https://github.com/outfoxxed/quickshell) booru implementation.

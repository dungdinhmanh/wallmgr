import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import RinUI

Item {
    id: root
    
    property var searchResults: []
    property int currentPage: 1
    property bool isLoading: false
    property var tagSuggestions: []
    property int selectedSuggestionIndex: 0
    property int tagSuggestionDelay: 250  // ms
    
    Connections {
        target: booruClient
        function onSearchCompleted(results) {
            isLoading = false
            searchResults = searchResults.concat(results)
            resultsModel.clear()
            for (var i = 0; i < searchResults.length; i++) {
                resultsModel.append(searchResults[i])
            }
        }
        function onSearchFailed(error) {
            isLoading = false
            statusLabel.text = "Error: " + error
        }
        function onTagSuggestions(query, suggestions) {
            console.log("[Autocomplete] Received", suggestions.length, "suggestions for query:", query)
            tagSuggestions = suggestions
            selectedSuggestionIndex = 0
        }
    }
    
    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 10
        spacing: 10
        
        // Search controls
        GridLayout {
            Layout.fillWidth: true
            columns: 4
            rowSpacing: 5
            columnSpacing: 10
            
            Text { 
                text: "Provider:"
                color: Theme.darkMode ? "#ffffff" : "#000000"
            }
            ComboBox {
                id: providerCombo
                Layout.columnSpan: 3
                Layout.fillWidth: true
                model: [
                    "yandere - All-rounder, good quality",
                    "konachan - Desktop wallpapers",
                    "zerochan - Clean, no NSFW",
                    "danbooru - Popular, best quantity",
                    "gelbooru - Large quantity",
                    "waifuim - Waifus only"
                ]
                currentIndex: 0
            }
            
            Text { 
                text: "Tags:"
                color: Theme.darkMode ? "#ffffff" : "#000000"
            }
            TextField {
                id: tagsField
                Layout.columnSpan: 2
                Layout.fillWidth: true
                placeholderText: "Enter tags separated by spaces..."
                onAccepted: searchButton.clicked()
                
                // Debounce timer for tag search
                Timer {
                    id: tagSearchTimer
                    interval: root.tagSuggestionDelay
                    repeat: false
                    onTriggered: {
                        var words = tagsField.text.trim().split(/\s+/)
                        if (words.length > 0 && words[words.length - 1].length >= 2) {
                            var providerKey = ["yandere", "konachan", "zerochan", "danbooru", "gelbooru", "waifuim"][providerCombo.currentIndex]
                            var lastWord = words[words.length - 1]
                            console.log("[Autocomplete] Triggering search for:", lastWord, "provider:", providerKey)
                            booruClient.triggerTagSearch(providerKey, lastWord)
                        } else {
                            root.tagSuggestions = []
                        }
                    }
                }
                
                onTextChanged: {
                    if (tagsField.text.length === 0) {
                        root.tagSuggestions = []
                        tagSearchTimer.stop()
                    } else {
                        tagSearchTimer.restart()
                    }
                }
                
                Keys.onPressed: function(event) {
                    if (tagSuggestionsFlow.visible) {
                        if (event.key === Qt.Key_Tab || event.key === Qt.Key_Enter || event.key === Qt.Key_Return) {
                            acceptSelectedSuggestion()
                            event.accepted = true
                        } else if (event.key === Qt.Key_Up) {
                            selectedSuggestionIndex = Math.max(0, selectedSuggestionIndex - 1)
                            event.accepted = true
                        } else if (event.key === Qt.Key_Down) {
                            selectedSuggestionIndex = Math.min(tagSuggestions.length - 1, selectedSuggestionIndex + 1)
                            event.accepted = true
                        }
                    }
                }
                
                function acceptSelectedSuggestion() {
                    if (selectedSuggestionIndex >= 0 && selectedSuggestionIndex < tagSuggestions.length) {
                        var words = tagsField.text.trim().split(/\s+/)
                        if (words.length > 0) {
                            words[words.length - 1] = tagSuggestions[selectedSuggestionIndex].name
                        } else {
                            words.push(tagSuggestions[selectedSuggestionIndex].name)
                        }
                        tagsField.text = words.join(" ") + " "
                        tagsField.cursorPosition = tagsField.text.length
                        root.tagSuggestions = []
                    }
                }
            }
            
            Button {
                id: searchButton
                text: "Search"
                onClicked: {
                    var providerKey = ["yandere", "konachan", "zerochan", "danbooru", "gelbooru", "waifuim"][providerCombo.currentIndex]
                    var tags = tagsField.text.trim().split(/\\s+/).filter(function(t) { return t.length > 0 })
                    
                    if (tags.length === 0) {
                        statusLabel.text = "Please enter at least one tag"
                        return
                    }
                    
                    // Clear previous results
                    searchResults = []
                    resultsModel.clear()
                    currentPage = 1
                    isLoading = true
                    statusLabel.text = "Searching..."
                    
                    booruClient.search(providerKey, tags, nsfwCheck.checked, parseInt(limitCombo.currentText), currentPage)
                }
            }
            
            CheckBox {
                id: nsfwCheck
                text: "Allow NSFW"
                checked: false
            }
            
            Text { 
                text: "Limit:"
                color: Theme.darkMode ? "#ffffff" : "#000000"
            }
            ComboBox {
                id: limitCombo
                model: ["10", "20", "30", "50", "100"]
                currentIndex: 1
            }
            
            Item { Layout.fillWidth: true }
        }
        
        Label {
            id: statusLabel
            text: "Enter tags and click Search to find wallpapers"
            Layout.fillWidth: true
        }
        
        // Tag suggestions
        Flow {
            id: tagSuggestionsFlow
            Layout.fillWidth: true
            spacing: 5
            visible: root.tagSuggestions.length > 0 && tagsField.activeFocus
            
            Repeater {
                model: root.tagSuggestions.slice(0, 10)
                
                Button {
                    property bool isSelected: index === root.selectedSuggestionIndex
                    
                    text: modelData.name + (modelData.count ? " (" + modelData.count + ")" : "")
                    
                    flat: !isSelected
                    highlighted: isSelected
                    
                    font.pixelSize: 11
                    padding: 6
                    
                    onClicked: {
                        root.selectedSuggestionIndex = index
                        tagsField.acceptSelectedSuggestion()
                    }
                    
                    onHoveredChanged: {
                        if (hovered) {
                            root.selectedSuggestionIndex = index
                        }
                    }
                }
            }
        }
        
        // Results grid with dynamic sizing
        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            
            Flow {
                id: resultsFlow
                width: parent.width
                spacing: 10
                padding: 10
                
                Repeater {
                    model: ListModel {
                        id: resultsModel
                    }
                    
                    delegate: Rectangle {
                        // Calculate dynamic size based on image aspect ratio
                        property real maxWidth: 400
                        property real maxHeight: 350
                        property real aspectRatio: model.width > 0 && model.height > 0 ? model.width / model.height : 1.5
                        
                        // Landscape (wide) images
                        property real itemWidth: aspectRatio > 1.3 ? maxWidth : (aspectRatio > 0.8 ? 300 : 250)
                        property real itemHeight: itemWidth / aspectRatio + 80  // +80 for info/buttons
                        
                        width: Math.min(itemWidth, resultsFlow.width - 20)
                        height: Math.min(itemHeight, maxHeight)
                        
                        color: Theme.darkMode ? "#2b2b2b" : "#f5f5f5"
                        border.color: Theme.darkMode ? "#404040" : "#ddd"
                        border.width: 1
                        radius: 8
                        
                        ColumnLayout {
                            anchors.fill: parent
                            anchors.margins: 8
                            spacing: 8
                            
                            // Image container with auto-resize placeholder
                            Item {
                                Layout.fillWidth: true
                                Layout.fillHeight: true
                                
                                // Dynamic gradient placeholder (to hơn hình một chút)
                                Rectangle {
                                    anchors.fill: parent
                                    anchors.margins: -5  // Larger than image
                                    visible: thumbnail.status !== Image.Ready
                                    radius: 6
                                    
                                    gradient: Gradient {
                                        GradientStop { position: 0.0; color: Theme.darkMode ? "#1a1a1a" : "#e5e5e5" }
                                        GradientStop { position: 1.0; color: Theme.darkMode ? "#2a2a2a" : "#f5f5f5" }
                                    }
                                    
                                    // Icon placeholder
                                    Text {
                                        anchors.centerIn: parent
                                        text: thumbnail.status === Image.Error ? "⚠️" : "🖼️"
                                        font.pixelSize: 56
                                        opacity: 0.3
                                    }
                                    
                                    Text {
                                        anchors.centerIn: parent
                                        anchors.verticalCenterOffset: 40
                                        text: thumbnail.status === Image.Error ? "Failed to load" : "Loading..."
                                        font.pixelSize: 11
                                        color: Theme.darkMode ? "#666" : "#999"
                                    }
                                }
                                
                                Image {
                                    id: thumbnail
                                    anchors.fill: parent
                                    source: model.preview_url || model.sample_url
                                    fillMode: Image.PreserveAspectFit
                                    asynchronous: true
                                    cache: false
                                    smooth: true
                                    
                                    BusyIndicator {
                                        anchors.centerIn: parent
                                        running: thumbnail.status === Image.Loading
                                        visible: running
                                        width: 48
                                        height: 48
                                    }
                                }
                            }
                            
                            // Resolution info với format đẹp hơn
                            Text {
                                Layout.fillWidth: true
                                text: "📐 " + model.width + " × " + model.height + " px"
                                font.pixelSize: 10
                                color: Theme.darkMode ? "#888" : "#777"
                                elide: Text.ElideRight
                                horizontalAlignment: Text.AlignHCenter
                            }
                            
                            // Action buttons
                            RowLayout {
                                Layout.fillWidth: true
                                spacing: 8
                                
                                Button {
                                    text: "Download"
                                    Layout.fillWidth: true
                                    onClicked: {
                                        var filename = "booru_" + model.id + ".jpg"
                                        downloadMgr.download(model.file_url, filename)
                                        statusLabel.text = "Downloading " + filename + "..."
                                    }
                                }
                                
                                Button {
                                    text: "Set"
                                    Layout.fillWidth: true
                                    onClicked: {
                                        downloadMgr.download(model.sample_url, "temp.jpg")
                                        statusLabel.text = "Setting wallpaper..."
                                    }
                                }
                            }
                        }
                        
                        // Right-click flyout
                        MouseArea {
                            anchors.fill: parent
                            acceptedButtons: Qt.RightButton
                            onClicked: {
                                imageFlyout.imageData = model
                                imageFlyout.open()
                            }
                        }
                        
                        // Hover effect
                        MouseArea {
                            anchors.fill: parent
                            hoverEnabled: true
                            acceptedButtons: Qt.NoButton
                            onEntered: parent.border.color = Theme.darkMode ? "#606060" : "#bbb"
                            onExited: parent.border.color = Theme.darkMode ? "#404040" : "#ddd"
                        }
                    }
                }
            }
        }
        
        BusyIndicator {
            Layout.alignment: Qt.AlignHCenter
            running: isLoading
            visible: running
        }
    }
    
    Flyout {
        id: imageFlyout
        property var imageData: null

        position: Position.Bottom
        image: imageData ? imageData.preview_url : ""
        text: imageData ? imageData.tags : ""
        maximumWidth: 300

        buttonBox: [
            Button {
                text: "Open file link"
                onClicked: {
                    if (imageFlyout.imageData) {
                        Qt.openUrlExternally(imageFlyout.imageData.file_url)
                    }
                    imageFlyout.close()
                }
            },
            Button {
                text: "Go to source"
                onClicked: {
                    if (imageFlyout.imageData && imageFlyout.imageData.source_url) {
                        Qt.openUrlExternally(imageFlyout.imageData.source_url)
                    }
                    imageFlyout.close()
                }
            },
            Button {
                text: "Download"
                onClicked: {
                    if (imageFlyout.imageData) {
                        var filename = "booru_" + imageFlyout.imageData.id + ".jpg"
                        downloadMgr.download(imageFlyout.imageData.file_url, filename)
                    }
                    imageFlyout.close()
                }
            }
        ]
    }
}

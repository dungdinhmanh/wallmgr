import QtQuick
import QtQuick.Controls
import QtQuick.Controls as Controls
import QtQuick.Layouts
import QtQuick.Dialogs
import Qt.labs.folderlistmodel
import RinUI

Item {
    id: root
    
    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 10
        spacing: 10
        
        RowLayout {
            Layout.fillWidth: true
            
            Text {
                text: "Wallpaper for my desktop"
                font.pixelSize: 16
                font.bold: true
                color: Theme.darkMode ? "#ffffff" : "#000000"
            }
            
            Item { Layout.fillWidth: true }
            
            Text {
                text: folderModel.count + " images"
                font.pixelSize: 12
                color: Theme.darkMode ? "#aaa" : "#666"
            }
        }
        
        // Main thumbnail grid
        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            
            GridView {
                id: gridView
                cellWidth: 220
                cellHeight: 200  // Tăng để có chỗ cho resolution info
                clip: true
                
                model: FolderListModel {
                    id: folderModel
                    folder: "file://" + config.lastFolder
                    nameFilters: ["*.jpg", "*.jpeg", "*.png", "*.bmp", "*.gif"]
                    showDirs: false
                }
                
                delegate: Item {
                    width: gridView.cellWidth
                    height: gridView.cellHeight
                    
                    Rectangle {
                        anchors.fill: parent
                        anchors.margins: 5
                        color: Theme.darkMode ? "#2b2b2b" : "#f5f5f5"
                        border.color: Theme.darkMode ? "#404040" : "#ddd"
                        border.width: 1
                        radius: 6
                        
                        ColumnLayout {
                            anchors.fill: parent
                            anchors.margins: 5
                            spacing: 4
                            
                            // Image container
                            Item {
                                Layout.fillWidth: true
                                Layout.fillHeight: true
                                
                                // Dynamic placeholder gradient
                                Rectangle {
                                    anchors.fill: parent
                                    visible: thumbnail.status !== Image.Ready
                                    radius: 4
                                    
                                    gradient: Gradient {
                                        GradientStop { position: 0.0; color: Theme.darkMode ? "#1a1a1a" : "#e0e0e0" }
                                        GradientStop { position: 1.0; color: Theme.darkMode ? "#2a2a2a" : "#f0f0f0" }
                                    }
                                    
                                    // Icon placeholder
                                    Text {
                                        anchors.centerIn: parent
                                        text: "🖼️"
                                        font.pixelSize: 48
                                        opacity: 0.3
                                        visible: thumbnail.status === Image.Null || thumbnail.status === Image.Error
                                    }
                                }
                                
                                Image {
                                    id: thumbnail
                                    anchors.fill: parent
                                    source: model.fileUrl || ""
                                    fillMode: Image.PreserveAspectFit
                                    asynchronous: true
                                    cache: true
                                    smooth: true
                                    
                                    // Loading indicator
                                    BusyIndicator {
                                        anchors.centerIn: parent
                                        running: thumbnail.status === Image.Loading
                                        visible: running
                                        width: 32
                                        height: 32
                                    }
                                }
                            }
                            
                            // Resolution info
                            Text {
                                Layout.fillWidth: true
                                text: thumbnail.sourceSize.width > 0 ? 
                                      "📐 " + thumbnail.sourceSize.width + " × " + thumbnail.sourceSize.height + " px" :
                                      ""
                                font.pixelSize: 9
                                color: Theme.darkMode ? "#888" : "#777"
                                elide: Text.ElideRight
                                horizontalAlignment: Text.AlignHCenter
                            }
                        }
                        
                        MouseArea {
                            anchors.fill: parent
                            onClicked: {
                                if (model.fileUrl) {
                                    var path = model.fileUrl.toString().replace("file://", "")
                                    wallpaperSetter.setWallpaper(path, config.wallpaperStyle)
                                }
                            }
                        }
                    }
                }
            }
        }
        
        // Controls section
        GridLayout {
            Layout.fillWidth: true
            columns: 4
            rowSpacing: 10
            columnSpacing: 10
            
            Text { 
                text: "Folder:"
                color: Theme.darkMode ? "#ffffff" : "#000000"
            }
            TextField {
                id: folderField
                Layout.columnSpan: 2
                Layout.fillWidth: true
                text: config.lastFolder
                readOnly: true
            }
            Button {
                text: "Browse..."
                onClicked: folderDialog.open()
            }
            
            Text { 
                text: "Style:"
                color: Theme.darkMode ? "#ffffff" : "#000000"
            }
            ComboBox {
                id: styleCombo
                Layout.columnSpan: 3
                model: ["Zoomed", "Centered", "Scaled", "Stretched", "Tiled"]
                currentIndex: model.indexOf(config.wallpaperStyle)
                onActivated: config.wallpaperStyle = currentText
            }
            
            CheckBox {
                id: allWorkspacesCheck
                text: "Apply to all workspaces"
                Layout.columnSpan: 4
                checked: config.applyAllWorkspaces
                onToggled: config.applyAllWorkspaces = checked
            }
            
            CheckBox {
                id: autoChangeCheck
                text: "Change the background"
                checked: config.autoChangeEnabled
                onToggled: config.autoChangeEnabled = checked
            }
            
            Text { 
                text: "in minutes:"
                color: Theme.darkMode ? "#ffffff" : "#000000"
            }
            
            Controls.SpinBox {
                id: intervalSpin
                from: 1
                to: 1440
                value: config.autoChangeInterval
                enabled: autoChangeCheck.checked
                onValueChanged: {
                    if (value !== config.autoChangeInterval) {
                        config.autoChangeInterval = value
                    }
                }
            }
            
            CheckBox {
                id: randomCheck
                text: "Random Order"
                checked: config.autoChangeRandom
                enabled: autoChangeCheck.checked
                onToggled: config.autoChangeRandom = checked
            }
        }
    }
    
    FolderDialog {
        id: folderDialog
        currentFolder: "file://" + config.lastFolder
        onAccepted: {
            var path = selectedFolder.toString().replace("file://", "")
            config.lastFolder = path
            folderField.text = path
            folderModel.folder = selectedFolder
        }
    }
}

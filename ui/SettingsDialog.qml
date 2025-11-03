import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs
import RinUI

Dialog {
    id: dialog
    title: "Settings"
    modal: true
    width: 500
    height: 350
    x: (parent.width - width) / 2
    y: (parent.height - height) / 2
    
    standardButtons: Dialog.Save | Dialog.Cancel
    
    onAccepted: {
        config.downloadFolder = downloadField.text
        config.cacheFolder = cacheField.text
        config.concurrentDownloads = concurrentSpin.value
        config.save_config()
    }
    
    onAboutToShow: {
        downloadField.text = config.downloadFolder
        cacheField.text = config.cacheFolder
        concurrentSpin.value = config.concurrentDownloads
        concurrentSlider.value = config.concurrentDownloads
    }
    
    contentItem: ColumnLayout {
        spacing: 15
        
        // Download folder
        Text {
            text: "Download Folder:"
            font.bold: true
            color: Theme.darkMode ? "#ffffff" : "#000000"
        }
        
        RowLayout {
            Layout.fillWidth: true
            
            TextField {
                id: downloadField
                Layout.fillWidth: true
                readOnly: true
            }
            
            Button {
                text: "Browse..."
                onClicked: downloadFolderDialog.open()
            }
        }
        
        // Cache folder
        Text {
            text: "Thumbnail Cache:"
            font.bold: true
            color: Theme.darkMode ? "#ffffff" : "#000000"
        }
        
        RowLayout {
            Layout.fillWidth: true
            
            TextField {
                id: cacheField
                Layout.fillWidth: true
                readOnly: true
            }
            
            Button {
                text: "Browse..."
                onClicked: cacheFolderDialog.open()
            }
        }
        
        // Concurrent downloads
        Text {
            text: "Concurrent Downloads:"
            font.bold: true
            color: Theme.darkMode ? "#ffffff" : "#000000"
        }
        
        RowLayout {
            Layout.fillWidth: true
            
            Slider {
                id: concurrentSlider
                Layout.fillWidth: true
                from: 1
                to: 10
                stepSize: 1
                snapMode: Slider.SnapAlways
                value: 3
                
                onValueChanged: {
                    if (concurrentSpin.value !== value) {
                        concurrentSpin.value = value
                    }
                }
            }
            
            SpinBox {
                id: concurrentSpin
                from: 1
                to: 10
                value: 3
                editable: true
                implicitWidth: 100
                
                onValueChanged: {
                    if (concurrentSlider.value !== value) {
                        concurrentSlider.value = value
                    }
                }
            }
        }
        
        Item { Layout.fillHeight: true }
    }
    
    // Folder dialogs
    FolderDialog {
        id: downloadFolderDialog
        currentFolder: "file://" + config.downloadFolder
        onAccepted: {
            downloadField.text = selectedFolder.toString().replace("file://", "")
        }
    }
    
    FolderDialog {
        id: cacheFolderDialog
        currentFolder: "file://" + config.cacheFolder
        onAccepted: {
            cacheField.text = selectedFolder.toString().replace("file://", "")
        }
    }
}

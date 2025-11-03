import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import RinUI

ApplicationWindow {
    property bool isRinUIWindow: true
    id: root
    visible: true
    width: 1200
    height: 800
    title: "wallmgr"
    
    Item {
        anchors.fill: parent
        
        // Main layout
        ColumnLayout {
        anchors.fill: parent
        spacing: 0
        
        // Toolbar
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 50
            color: Theme.darkMode ? "#2b2b2b" : "#f3f3f3"
            
            RowLayout {
                anchors.fill: parent
                anchors.margins: 10
                
                Text {
                    text: "wallmgr"
                    font.pixelSize: 18
                    font.bold: true
                    color: Theme.darkMode ? "#ffffff" : "#000000"
                }
                
                Item { Layout.fillWidth: true }
                
                RoundButton {
                    text: "⚙"
                    onClicked: {
                        if (!settingsLoader.item) {
                            settingsLoader.sourceComponent = settingsComponent
                        }
                        settingsLoader.item.open()
                    }
                }
            }
        }
        
        // Tab bar
        TabBar {
            id: tabBar
            Layout.fillWidth: true
            
            TabButton {
                text: "Local"
            }
            TabButton {
                text: "Official"
            }
            TabButton {
                text: "Online"
            }
        }
        
        // Tab content
        StackLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            currentIndex: tabBar.currentIndex
            
            LocalTab {}
            OfficialTab {}
            OnlineTab {}
        }
        } // end ColumnLayout
        
        // Settings dialog loader
        Loader {
            id: settingsLoader
        }
        
        Component {
            id: settingsComponent
            SettingsDialog {}
        }
    }
}

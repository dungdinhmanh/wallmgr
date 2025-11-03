import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    ColumnLayout {
        anchors.centerIn: parent
        spacing: 20
        
        Label {
            text: "Coming Soon"
            font.pixelSize: 32
            font.bold: true
            Layout.alignment: Qt.AlignHCenter
        }
        
        Label {
            text: "Official wallpaper collections will be available here"
            font.pixelSize: 14
            Layout.alignment: Qt.AlignHCenter
            opacity: 0.7
        }
    }
}

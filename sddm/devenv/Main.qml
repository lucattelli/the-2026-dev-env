// Login screen for SDDM (Qt 6 greeter). Plain QtQuick only, so it needs no
// QML modules beyond what SDDM itself depends on.
import QtQuick

Rectangle {
    id: root
    color: config.backgroundColor || "#15151b"

    // The desktop's Ardósia palette (desktop/theme): lavender only on focus
    // and the sign-in button.
    readonly property color textColor: "#e7e6ef"
    readonly property color mutedColor: "#9c9aae"
    readonly property color fieldColor: "#1e1e27"
    readonly property color lineColor: "#2b2b37"
    readonly property color accentColor: "#9d8cff"
    readonly property color errorColor: "#f2b8b5"
    readonly property string fontFamily: config.font || "Inter"

    property string userName: userModel.lastUser
    property string realName: ""
    property var sessions: []
    property int sessionIndex: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    property string message: ""

    function login() {
        if (password.text === "")
            return
        message = ""
        sddm.login(userName, password.text, sessionIndex)
    }

    // The user's display name, and a fallback when there's no last user.
    Repeater {
        model: userModel
        Item {
            Component.onCompleted: {
                if (root.userName === "" && index === 0)
                    root.userName = model.name
                if (model.name === root.userName)
                    root.realName = model.realName || model.name
            }
        }
    }
    // Session names, to show and cycle through.
    Repeater {
        model: sessionModel
        Item {
            Component.onCompleted: {
                var s = root.sessions.slice()
                s[index] = model.name
                root.sessions = s
            }
        }
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            password.text = ""
            root.message = "Wrong password"
            shake.restart()
            password.forceActiveFocus()
        }
    }

    Image {
        anchors.fill: parent
        source: config.background || ""
        fillMode: Image.PreserveAspectCrop
        sourceSize.width: width
        sourceSize.height: height
        asynchronous: false
        smooth: true
    }
    // A soft shade from the top, so the clock reads well on any background.
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: Qt.rgba(0.08, 0.08, 0.11, 0.25) }
            GradientStop { position: 0.6; color: Qt.rgba(0.08, 0.08, 0.11, 0.0) }
        }
    }

    // Clock
    Column {
        id: clock
        anchors.horizontalCenter: parent.horizontalCenter
        y: parent.height * 0.14
        spacing: 4
        property date now: new Date()
        Timer {
            interval: 1000; running: true; repeat: true
            onTriggered: clock.now = new Date()
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.formatTime(clock.now, "HH:mm")
            color: root.textColor
            font.family: root.fontFamily
            font.pixelSize: 112
            font.weight: Font.Light
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.formatDate(clock.now, "dddd, d MMMM")
            color: root.mutedColor
            font.family: root.fontFamily
            font.pixelSize: 22
        }
    }

    // User and password
    Column {
        id: form
        anchors.horizontalCenter: parent.horizontalCenter
        y: parent.height * 0.46
        spacing: 18

        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            width: 84; height: 84; radius: 42
            color: root.fieldColor
            border.color: root.lineColor
            border.width: 1
            Text {
                anchors.centerIn: parent
                text: (root.realName || root.userName || "?").charAt(0).toUpperCase()
                color: root.textColor
                font.family: root.fontFamily
                font.pixelSize: 36
                font.weight: Font.Medium
            }
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: root.realName || root.userName
            color: root.textColor
            font.family: root.fontFamily
            font.pixelSize: 22
            font.weight: Font.Medium
        }

        Item {
            id: fieldBox
            width: 320; height: 46
            anchors.horizontalCenter: parent.horizontalCenter
            SequentialAnimation {
                id: shake
                loops: 2
                NumberAnimation { target: fieldBox; property: "anchors.horizontalCenterOffset"; to: -10; duration: 50 }
                NumberAnimation { target: fieldBox; property: "anchors.horizontalCenterOffset"; to: 10; duration: 100 }
                NumberAnimation { target: fieldBox; property: "anchors.horizontalCenterOffset"; to: 0; duration: 50 }
            }
            Rectangle {
                anchors.fill: parent
                radius: height / 2
                color: root.fieldColor
                border.width: 1
                border.color: password.activeFocus ? root.accentColor : root.lineColor
            }
            TextInput {
                id: password
                anchors.left: parent.left
                anchors.right: go.left
                anchors.leftMargin: 20
                anchors.rightMargin: 8
                anchors.verticalCenter: parent.verticalCenter
                echoMode: TextInput.Password
                passwordCharacter: "\u2022"
                color: root.textColor
                selectionColor: root.accentColor
                font.family: root.fontFamily
                font.pixelSize: 18
                font.letterSpacing: 2
                focus: true
                clip: true
                Keys.onReturnPressed: root.login()
                Keys.onEnterPressed: root.login()
                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    visible: password.text === ""
                    text: "Password"
                    color: root.mutedColor
                    opacity: 0.8
                    font.family: root.fontFamily
                    font.pixelSize: 17
                }
            }
            // Arrow button
            Rectangle {
                id: go
                width: 34; height: 34; radius: 17
                anchors.right: parent.right
                anchors.rightMargin: 6
                anchors.verticalCenter: parent.verticalCenter
                color: goArea.containsMouse ? "#b4a8ff" : root.accentColor
                Canvas {
                    anchors.fill: parent
                    onPaint: {
                        var c = getContext("2d")
                        c.reset()
                        c.strokeStyle = "#15151b"
                        c.lineWidth = 2
                        c.lineCap = "round"
                        c.lineJoin = "round"
                        c.beginPath()
                        c.moveTo(11, 17); c.lineTo(23, 17)
                        c.moveTo(18, 12); c.lineTo(23, 17); c.lineTo(18, 22)
                        c.stroke()
                    }
                }
                MouseArea {
                    id: goArea
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: root.login()
                }
            }
        }

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            height: 20
            text: root.message !== "" ? root.message
                : (keyboard.capsLock ? "Caps Lock is on" : "")
            color: root.message !== "" ? root.errorColor : root.mutedColor
            font.family: root.fontFamily
            font.pixelSize: 15
        }
    }

    // Bottom bar: host on the left; session and power on the right.
    component BarButton: Text {
        id: b
        signal activated()
        color: area.containsMouse ? root.textColor : root.mutedColor
        font.family: root.fontFamily
        font.pixelSize: 15
        MouseArea {
            id: area
            anchors.fill: parent
            anchors.margins: -6
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: b.activated()
        }
    }

    Text {
        anchors.left: parent.left
        anchors.bottom: parent.bottom
        anchors.margins: 28
        text: sddm.hostName
        color: root.mutedColor
        font.family: root.fontFamily
        font.pixelSize: 15
    }
    Row {
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: 28
        spacing: 28
        BarButton {
            visible: root.sessions.length > 0
            text: root.sessions[root.sessionIndex] || ""
            onActivated: root.sessionIndex = (root.sessionIndex + 1) % root.sessions.length
        }
        BarButton { text: "Suspend"; visible: sddm.canSuspend; onActivated: sddm.suspend() }
        BarButton { text: "Restart"; visible: sddm.canReboot; onActivated: sddm.reboot() }
        BarButton { text: "Shut down"; visible: sddm.canPowerOff; onActivated: sddm.powerOff() }
    }

    Component.onCompleted: password.forceActiveFocus()
}

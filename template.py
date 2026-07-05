# -*- coding: utf-8 -*-

from PyQt5 import QtCore, QtGui, QtWidgets


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1051, 592)

        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")

        main_layout = QtWidgets.QHBoxLayout(self.centralwidget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.Chats = QtWidgets.QWidget(self.centralwidget)
        self.Chats.setObjectName("Chats")
        self.Chats.setMinimumWidth(261)
        self.Chats.setMaximumWidth(261)
        self.Chats.setStyleSheet("""
            QWidget#Chats {
                background-color: #f5f5f5;
                border-right: 1px solid #e0e0e0;
            }
        """)

        # Layout для левой панели
        self.chat_layout = QtWidgets.QVBoxLayout(self.Chats)
        self.chat_layout.setContentsMargins(0, 0, 0, 0)
        self.chat_layout.setSpacing(0)
        self.chat_layout.setAlignment(QtCore.Qt.AlignTop)

        # Заголовок "Чаты"
        self.label_2 = QtWidgets.QLabel(self.Chats)
        font = QtGui.QFont()
        font.setFamily("Segoe UI")
        font.setPointSize(20)
        font.setBold(True)
        self.label_2.setFont(font)
        self.label_2.setAlignment(QtCore.Qt.AlignCenter)
        self.label_2.setObjectName("label_2")
        self.label_2.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                padding: 15px 10px;
                background-color: #f5f5f5;
                border-bottom: 1px solid #e0e0e0;
            }
        """)
        self.chat_layout.addWidget(self.label_2)

        self.pushButton = QtWidgets.QPushButton()
        font = QtGui.QFont()
        font.setFamily("MingLiU-ExtB")
        font.setPointSize(16)
        self.pushButton.setFont(font)
        self.pushButton.setLayoutDirection(QtCore.Qt.LeftToRight)
        self.pushButton.setObjectName("pushButton")
        self.pushButton.setStyleSheet("""
            QPushButton {
                background-color: #3390EC;
                color: white;
                border: none;
                padding: 12px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #1E7FD1;
            }
        """)

        # Правая панель
        right_panel = QtWidgets.QWidget(self.centralwidget)
        right_panel.setObjectName("right_panel")
        right_layout = QtWidgets.QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # Заголовок чата
        self.label = QtWidgets.QLabel(right_panel)
        font = QtGui.QFont()
        font.setFamily("Segoe UI")
        font.setPointSize(18)
        self.label.setFont(font)
        self.label.setAlignment(QtCore.Qt.AlignCenter)
        self.label.setObjectName("label")
        self.label.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                padding: 10px;
                background-color: #ffffff;
                border-bottom: 2px solid #3390EC;
            }
        """)
        right_layout.addWidget(self.label)

        # Область чата
        self.groupBox_2 = QtWidgets.QWidget(right_panel)
        self.groupBox_2.setObjectName("groupBox_2")
        self.groupBox_2.setStyleSheet("""
            QWidget#groupBox_2 {
                background-color: #fafafa;
            }
        """)
        right_layout.addWidget(self.groupBox_2, 1)

        # Нижняя панель с полем ввода и кнопкой
        bottom_panel = QtWidgets.QWidget(right_panel)
        bottom_panel.setObjectName("bottom_panel")
        bottom_panel.setStyleSheet("""
            QWidget#bottom_panel {
                background-color: #ffffff;
                border-top: 1px solid #e0e0e0;
                padding: 10px;
            }
        """)
        bottom_layout = QtWidgets.QHBoxLayout(bottom_panel)
        bottom_layout.setContentsMargins(10, 10, 10, 10)
        bottom_layout.setSpacing(10)

        # Поле ввода
        self.textEdit = QtWidgets.QTextEdit(bottom_panel)
        self.textEdit.setObjectName("textEdit")
        self.textEdit.setPlaceholderText("Введите сообщение...")
        self.textEdit.setMaximumHeight(50)
        self.textEdit.setStyleSheet("""
            QTextEdit {
                background-color: #f5f5f5;
                border: 1px solid #e0e0e0;
                border-radius: 20px;
                padding: 8px 15px;
                font-family: "Segoe UI";
                font-size: 13px;
            }
            QTextEdit:focus {
                border: 1px solid #3390EC;
            }
        """)
        bottom_layout.addWidget(self.textEdit, 1)

        # Кнопка отправки
        self.sendButton = QtWidgets.QPushButton(bottom_panel)
        self.sendButton.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        self.sendButton.setObjectName("sendButton")
        self.sendButton.setFixedSize(45, 45)
        self.sendButton.setStyleSheet("""
            QPushButton {
                background-color: #3390EC;
                color: white;
                border: none;
                border-radius: 22px;
                font-size: 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1E7FD1;
            }
            QPushButton:pressed {
                background-color: #166BB0;
            }
        """)
        bottom_layout.addWidget(self.sendButton)

        right_layout.addWidget(bottom_panel)

        # Добавляем панели в главный layout
        main_layout.addWidget(self.Chats)
        main_layout.addWidget(right_panel, 1)

        MainWindow.setCentralWidget(self.centralwidget)

        self.retranslateUi(MainWindow)
        QtCore.QMetaObject.connectSlotsByName(MainWindow)

    def retranslateUi(self, MainWindow):
        _translate = QtCore.QCoreApplication.translate
        MainWindow.setWindowTitle(_translate("MainWindow", "Chat Application"))
        self.pushButton.setText(_translate("MainWindow", "Общий чат"))
        self.label_2.setText(_translate("MainWindow", " Чаты"))
        self.sendButton.setText(_translate("MainWindow", "➤"))
        self.label.setText(_translate("MainWindow", "Username"))
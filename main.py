import sys
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import (QApplication, QMainWindow, QDialog, QLineEdit,
                             QMessageBox, QPushButton, QWidget, QScrollArea,
                             QVBoxLayout, QHBoxLayout, QLabel)
import client
from start_wdg import Ui_Form
from template import Ui_MainWindow
from qasync import QEventLoop
import asyncio
import html as html_module

HOST = '192.168.1.29'
PORT = 8888


class ChatSession:
    def __init__(self, name: str, is_general: bool = False):
        self.name = name
        self.is_general = is_general
        self.messages: list[dict] = []
        self.container: QWidget = None
        self.layout: QVBoxLayout = None
        self.scroll: QScrollArea = None

    def add_msg(self, sender: str, text: str, is_mine: bool):
        msg = {"sender": sender, "text": text, "is_mine": is_mine}
        self.messages.append(msg)
        if self.container:
            self._add_msg_widget(msg)

    def _add_msg_widget(self, msg: dict):
        try:
            wrapper = QWidget(self.container)
            wrapper_layout = QHBoxLayout(wrapper)
            wrapper_layout.setContentsMargins(0, 0, 0, 0)

            escaped_text = html_module.escape(msg['text']).replace('\n', '<br>')
            sender_name = html_module.escape(msg['sender'])

            bubble = QLabel()
            bubble.setWordWrap(True)
            bubble.setMaximumWidth(750)
            bubble.setSizePolicy(QtWidgets.QSizePolicy.Preferred, QtWidgets.QSizePolicy.Preferred)

            if msg['is_mine']:
                html_content = (
                    f'<div style="color: #FFE4B5; '
                    f'font-weight: 600; font-size: 12px; margin-bottom: 2px; '
                    f'text-align: right;">'
                    f'{sender_name}</div>'
                    f'<div style="color: white; font-size: 14px;">'
                    f'{escaped_text}</div>'
                )
                bubble.setStyleSheet(
                    "QLabel { background-color: #3390EC; color: white; "
                    "border-top-left-radius: 12px; border-bottom-left-radius: 12px; "
                    "border-top-right-radius: 4px; border-bottom-right-radius: 4px; "
                    "padding: 8px 12px; }"
                )
                bubble.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignTop)
                wrapper_layout.addStretch()
                wrapper_layout.addWidget(bubble)
            else:
                sender_color = self._get_user_color(msg['sender'])
                html_content = (
                    f'<div style="color: {sender_color}; '
                    f'font-weight: 600; font-size: 13px; margin-bottom: 2px;">'
                    f'{sender_name}</div>'
                    f'<div style="color: #000000; font-size: 14px;">'
                    f'{escaped_text}</div>'
                )
                bubble.setStyleSheet(
                    "QLabel { background-color: #E0E0E0; color: black; "
                    "border-top-right-radius: 12px; border-bottom-right-radius: 12px; "
                    "border-top-left-radius: 4px; border-bottom-left-radius: 4px; "
                    "padding: 8px 12px; }"
                )
                bubble.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignTop)
                wrapper_layout.addWidget(bubble)
                wrapper_layout.addStretch()

            bubble.setText(html_content)
            bubble.adjustSize()
            self.layout.insertWidget(self.layout.count() - 1, wrapper)
            wrapper.show()

            if self.scroll and self.scroll.verticalScrollBar():
                def scroll_down():
                    if self.scroll and self.scroll.verticalScrollBar():
                        self.scroll.verticalScrollBar().setValue(
                            self.scroll.verticalScrollBar().maximum()
                        )
                QtCore.QTimer.singleShot(10, scroll_down)
        except Exception as e:
            print(f"Ошибка при добавлении сообщения: {e}")

    def _get_user_color(self, username: str) -> str:
        colors = [
            '#FF5722', '#2196F3', '#4CAF50', '#9C27B0', '#F44336',
            '#00BCD4', '#FF9800', '#795548', '#607D8B', '#E91E63',
        ]
        hash_value = abs(hash(username)) % len(colors)
        return colors[hash_value]

    def show(self, parent_widget):
        if self.container is None:
            if parent_widget.layout() is None:
                QVBoxLayout(parent_widget)
                parent_widget.layout().setContentsMargins(0, 0, 0, 0)

            self.scroll = QScrollArea(parent_widget)
            self.scroll.setWidgetResizable(True)
            self.scroll.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
            self.scroll.setStyleSheet(
                "QScrollArea { border: none; background-color: transparent; }"
            )

            self.container = QWidget()
            self.container.setMinimumWidth(200)
            self.layout = QVBoxLayout(self.container)
            self.layout.setSpacing(8)
            self.layout.setContentsMargins(10, 10, 10, 10)
            self.layout.addStretch()

            self.scroll.setWidget(self.container)

            parent_widget.layout().addWidget(self.scroll)

            for msg in self.messages:
                self._add_msg_widget(msg)

            self.scroll.show()
        else:
            # Если scroll был удалён из layout при hide() — добавляем обратно
            parent = self.scroll.parent()
            if parent and parent.layout():
                already_in_layout = any(
                    parent.layout().itemAt(i).widget() is self.scroll
                    for i in range(parent.layout().count())
                )
                if not already_in_layout:
                    parent.layout().addWidget(self.scroll)
            self.scroll.show()
            self.container.show()

    def hide(self):
        if self.container:
            self.container.hide()
        if self.scroll:
            self.scroll.hide()
            parent = self.scroll.parent()
            if parent and parent.layout():
                parent.layout().removeWidget(self.scroll)


class ChatButton(QPushButton):
    """Кнопка чата с двумя состояниями: активное (синее) и неактивное (серое)"""

    STYLE_INACTIVE = """
        QPushButton {
            background-color: #f5f5f5;
            color: #2c3e50;
            border: none;
            border-bottom: 1px solid #e0e0e0;
            padding: 12px 15px;
            font-weight: 600;
            text-align: left;
        }
        QPushButton:hover {
            background-color: #e8e8e8;
        }
        QPushButton:pressed {
            background-color: #d0d0d0;
        }
    """

    STYLE_ACTIVE = """
        QPushButton {
            background-color: #3390EC;
            color: white;
            border: none;
            padding: 12px 15px;
            font-weight: 600;
            text-align: left;
        }
        QPushButton:hover {
            background-color: #1E7FD1;
        }
        QPushButton:pressed {
            background-color: #166BB0;
        }
    """

    def __init__(self, username: str, parent=None):
        super().__init__(parent)
        self.username = username
        self.setText(username)
        font = QtGui.QFont("Segoe UI", 13)
        font.setBold(True)
        self.setFont(font)
        self.setMinimumHeight(51)
        self.setMaximumHeight(51)
        self.setStyleSheet(self.STYLE_INACTIVE)

    def set_active(self, active: bool):
        """Переключает стиль кнопки между активным и неактивным состоянием"""
        self.setStyleSheet(self.STYLE_ACTIVE if active else self.STYLE_INACTIVE)


class AuthDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ui = Ui_Form()
        self.ui.setupUi(self)
        self.setModal(True)
        self.ui.lineEdit_2.setEchoMode(QLineEdit.Password)
        self.ui.pushButton.clicked.connect(self._on_login_clicked)

    def _on_login_clicked(self):
        login = self.ui.lineEdit.text().strip()
        password = self.ui.lineEdit_2.text().strip()
        if not login or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля!")
            return
        self.accept()

    def get_login(self) -> str:
        return self.ui.lineEdit.text().strip()


class ChatMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.reader = None
        self.writer = None
        self.chat_buttons = []
        self.chat_button_map = {}
        self.chats: dict[str, ChatSession] = {}
        self.current_chat: ChatSession = None
        self.current_username = None

        self.general_chat = ChatSession("Общий чат", is_general=True)
        self.chats["Общий чат"] = self.general_chat

        # Заменяем обычную кнопку "Общий чат" на ChatButton
        # Сначала удаляем оригинальную кнопку из layout
        self.ui.chat_layout.removeWidget(self.ui.pushButton)
        self.ui.pushButton.deleteLater()

        # Создаем ChatButton для общего чата
        general_btn = ChatButton("Общий чат", parent=self.ui.Chats)
        general_btn.set_active(True)  # По умолчанию активна
        self.ui.chat_layout.addWidget(general_btn)
        self.chat_button_map["Общий чат"] = general_btn

        # Подключаем сигналы
        general_btn.clicked.connect(lambda: self._on_chat_clicked("Общий чат"))
        self.ui.textEdit.installEventFilter(self)
        self.ui.sendButton.clicked.connect(self._send_message)

    def eventFilter(self, obj, event):
        if obj == self.ui.textEdit and event.type() == QtCore.QEvent.KeyPress:
            if event.key() in (QtCore.Qt.Key_Return, QtCore.Qt.Key_Enter):
                if event.modifiers() & QtCore.Qt.ShiftModifier:
                    return False
                else:
                    self._send_message()
                    return True
        return super().eventFilter(obj, event)

    async def connect_to_server(self, username: str):
        try:
            self.reader, self.writer = await client.connect(HOST, PORT, username)
            self.current_username = username
            print(f"Connected as: {username}")
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка подключения:\n{e}")
            sys.exit()
        asyncio.create_task(client.receive_messages(self.reader, self._on_message))
        self._on_chat_clicked("Общий чат")

    def _on_message(self, text):
        print(f"RECEIVED: {text}")
        if '/users_packet:' in text:
            users_str = text.split('/users_packet:')[1].strip()
            self.create_chat_buttons(users_str.split(',') if users_str else [])
            return

        if text.startswith('[GENERAL]') or text.startswith('[PRIVATE]'):
            is_private = text.startswith('[PRIVATE]')
            prefix = '[PRIVATE] ' if is_private else '[GENERAL] '
            payload = text[len(prefix):]
            if ']:' in payload:
                sender = payload[1:payload.index(']:')]

                msg_text = payload[payload.index(']:') + 2:]

                msg_text = msg_text.replace('<<NEWLINE>>', '\n')

                is_mine = (sender == self.current_username)
                if is_private:
                    if sender not in self.chats:
                        self.chats[sender] = ChatSession(sender)
                    self.chats[sender].add_msg(sender, msg_text, is_mine)
                else:
                    self.general_chat.add_msg(sender, msg_text, is_mine)

    def _send_message(self):
        text = self.ui.textEdit.toPlainText()
        if not text.strip():
            return

        target_chat = self.current_chat if self.current_chat else self.general_chat
        target_chat.add_msg(self.current_username, text, is_mine=True)

        if target_chat.is_general:
            server_msg = text
        else:
            server_msg = f"/{target_chat.name} {text}"

        server_msg = server_msg.replace('\n', '<<NEWLINE>>')

        asyncio.create_task(client.send_messages(self.writer, server_msg))
        self.ui.textEdit.clear()

    def closeEvent(self, event):
        client.disconnect(self.writer)
        event.accept()

    def create_chat_buttons(self, usernames: list):
        for btn in self.chat_buttons:
            self.ui.chat_layout.removeWidget(btn)
            btn.deleteLater()
        self.chat_buttons.clear()

        keys_to_remove = [k for k in self.chat_button_map if k != "Общий чат"]
        for k in keys_to_remove:
            del self.chat_button_map[k]

        other_users = [u for u in usernames if u and u != self.current_username]
        for username in other_users:
            btn = ChatButton(username, parent=self.ui.Chats)
            btn.clicked.connect(lambda checked, name=username: self._on_chat_clicked(name))
            self.ui.chat_layout.addWidget(btn)
            self.chat_buttons.append(btn)
            self.chat_button_map[username] = btn

    def _set_active_chat(self, name: str):
        """Выделяет активный чат синим, остальные делает серыми"""
        for chat_name, btn in self.chat_button_map.items():
            btn.set_active(chat_name == name)

    def _on_chat_clicked(self, name):
        print(f"Switching to chat: {name}")
        if name not in self.chats:
            self.chats[name] = ChatSession(name)
        if self.current_chat:
            self.current_chat.hide()
        self.current_chat = self.chats[name]
        self.current_chat.show(self.ui.groupBox_2)
        self.ui.label.setText(name)

        # Обновляем стили кнопок
        self._set_active_chat(name)


def main():
    app = QApplication(sys.argv)
    loop = QEventLoop(app)
    asyncio.set_event_loop(loop)

    async def init():
        main_window = ChatMainWindow()
        main_window.show()
        auth_dialog = AuthDialog(parent=main_window)
        if auth_dialog.exec_() != QDialog.Accepted:
            loop.stop()
            return
        username = auth_dialog.get_login()
        await main_window.connect_to_server(username)

    loop.create_task(init())
    with loop:
        loop.run_forever()


if __name__ == "__main__":
    main()

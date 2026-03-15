from PyQt5 import QtCore, QtGui, QtWidgets
import socket
import sys
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QMainWindow, QApplication, QMessageBox


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.resize(400, 700)
        self.setWindowTitle('login')
        self.setStyleSheet('QMainWindow{background-image: url("black.png")}')
        self.label1 = QtWidgets.QLabel('Вход в игру', self)
        self.label1.resize(400, 100)
        self.label1.setFont(QtGui.QFont('Comic sans', 25))
        self.label1.setAlignment(Qt.AlignCenter)
        self.label1.setStyleSheet('color:white')
        self.label2 = QtWidgets.QLabel('IP-адрес', self)
        self.label2.setFont(QtGui.QFont('Comic sans', 15))
        self.label2.resize(300, 50)
        self.label2.move(155, 170)
        self.label2.setStyleSheet('color:white')
        self.lineEdit1 = QtWidgets.QLineEdit(self)
        # self.lineEdit1.setFont(QtGui.QFont('Comic sans', 15))
        strlist = ['localhost:10000']
        completer = QtWidgets.QCompleter(strlist, self.lineEdit1)
        self.lineEdit1.setCompleter(completer)
        self.lineEdit1.setText('localhost:10000')
        self.lineEdit1.resize(300, 30)
        self.lineEdit1.move(50, 220)
        self.label3 = QtWidgets.QLabel('Никнейм', self)
        self.label3.setFont(QtGui.QFont('Comic sans', 15))
        self.label3.resize(300, 50)
        self.label3.move(150, 250)
        self.label3.setStyleSheet('color:white')
        self.lineEdit2 = QtWidgets.QLineEdit(self)
        self.lineEdit2.resize(300, 30)
        self.lineEdit2.move(50, 300)
        self.label4 = QtWidgets.QLabel('Пароль', self)
        self.label4.setFont(QtGui.QFont('Comic sans', 15))
        self.label4.resize(300, 50)
        self.label4.move(160, 330)
        self.label4.setStyleSheet('color:white')
        self.lineEdit3 = QtWidgets.QLineEdit(self)
        self.lineEdit3.resize(300, 30)
        self.lineEdit3.move(50, 380)
        self.lineEdit3.setEchoMode(QtWidgets.QLineEdit.Password)
        self.button = QtWidgets.QPushButton('Вход', self)
        self.button.setFont(QtGui.QFont('Comic sans', 18))
        self.button.resize(220, 60)
        self.button.move(90, 500)
        self.button.clicked.connect(self.connect)
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.recv)
        self.timer.setInterval(100)

    def connect(self):
        nickname = self.lineEdit2.text()
        password = self.lineEdit3.text()
        print(nickname, password)
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.client_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        try:
            ip, port = self.lineEdit1.text().split(':')
            self.client_socket.connect((ip, int(port)))
            msg = f'{nickname},{password}'
            self.client_socket.send(msg.encode())
            self.timer.start()
        except:
            QMessageBox.warning(self, 'Ошибка', 'Возникла непредвиденная ошибка')

    def recv(self):
        try:
            msg = self.client_socket.recv(1024).decode()
            print(msg)
            if msg == 'Вы зарегистрированы':
                QMessageBox.information(self, 'Уведомление', 'Вы успешно зарегистрированы')
            elif msg == 'Пароль введён верно':
                QMessageBox.information(self, 'Уведомление', 'Пароль введён верно')
            elif msg == 'Неверный пароль':
                QMessageBox.information(self, 'Уведомление', 'Неверный пароль')
            self.timer.stop()
        except:
            pass


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = Window()
    window.show()
    sys.exit(app.exec_())

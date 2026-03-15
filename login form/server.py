from PyQt5 import QtCore, QtGui, QtWidgets
import sys
import socket
from PyQt5.QtWidgets import QMainWindow, QApplication
from database import session, User


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.create_socket()
        self.timer = QtCore.QTimer()
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.accept_connection)
        self.timer.start()

    def create_socket(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.bind(('localhost', 10000))
        self.sock.listen(2)
        self.sock.setblocking(False)

    def accept_connection(self):
        try:
            new_socket, address = self.sock.accept()
            nickname_password = new_socket.recv(1024).decode()
            nickname, password = nickname_password.split(',')
            print(nickname_password)
            data = session.query(User).filter(User.name == nickname).all()
            print(data)
            if data == []:
                user = User(name=nickname, password=password)
                session.add(user)
                session.commit()
                new_socket.send('Вы зарегистрированы'.encode())
            else:
                user = data[0]
                if user.password == password:
                    new_socket.send('Пароль введён верно'.encode())
                else:
                    new_socket.send('Неверный пароль'.encode())
        except BlockingIOError:
            pass


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = Window()
    window.show()
    sys.exit(app.exec_())

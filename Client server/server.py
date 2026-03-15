import socket
import time
import pygame
from db import session, Player


class LocalPlayer:
    def __init__(self, id, name, color, sock, addr):
        self.id = id
        self.db: Player = session.get(Player, self.id)
        self.sock = sock
        self.name = name
        self.color = color
        self.address = addr
        self.x = 500
        self.y = 500
        self.size = 50
        self.errors = 0
        self.abs_speed = 1
        self.speed_x = 0
        self.speed_y = 0

    def get_vector(self, vector: str):
        if vector.startswith('<') and vector.endswith('>') and vector.count('<') == 1 and vector.count(
                '>') == 1:  # начинается и заканчивается с символа, количество символа в строке
            vector = vector.strip('<>')  # удаляет начальные и конечные символы строки
            vector = vector.split(',')  # разделяет строку
            vector = list(map(float, vector))  # применяет функцию к каждому элементу объекта
            return vector
        return ''

    def change_speed(self, vector: list[float]):
        if vector:
            self.speed_x = self.abs_speed * vector[0]
            self.speed_y = self.abs_speed * vector[1]

    def coords_update(self):
        if 0 < self.x + self.speed_x < 5000:
            self.x += self.speed_x
        else:
            self.x += 0
        if 0 < self.y + self.speed_y < 5000:
            self.y += self.speed_y
        else:
            self.y += 0


def get_name_and_color(name_color: str):
    if name_color.startswith('<') and name_color.endswith('>') and name_color.count('<') == 1 and name_color.count(
            '>') == 1:  # начинается и заканчивается с символа, количество символа в строке
        name_color = name_color.strip('<>')  # удаляет начальные и конечные символы строки
        name_color = name_color.split(',')  # разделяет строку
        return name_color
    return ''


# Интерфейс
PLAY_WIDTH = 5000
PLAY_HEIGHT = 5000
WIDTH = 500
HEIGHT = 500
FPS = 60
TITLE = 'Сервер'
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(TITLE)
clock = pygame.time.Clock()
main_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # coздаёт новый сокет
main_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)  # настройка параметров
main_socket.bind(('localhost', 10000))  # связывает сокет с адресом и портом
main_socket.listen(5)  # максимальное кол-во подключений
main_socket.setblocking(False)  # снимает блокировку
k = True
players = {}
while k:
    screen.fill('green')
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            k = False
    try:
        new_socket, address = main_socket.accept()  # принимает подключения
        name_color = new_socket.recv(1024).decode()  # принимает данные
        print(name_color)
        print(type(name_color))
        name, color = get_name_and_color(name_color)
        print(f'Подключился: {address}')
        new_socket.setblocking(False)
        address = f'({address[0]},{address[1]})'
        player = Player(name, color, address)
        session.merge(player)
        session.commit()
        data = session.query(Player).filter(Player.address == address)
        for p in data:
            player = LocalPlayer(p.id, p.name, p.color, new_socket, p.address)
            players[p.id] = player
    except BlockingIOError:
        pass
    players_items = list(players.items())
    for id, player in players_items:
        try:
            data = player.sock.recv(1024).decode()  # принимает данные
            vector = player.get_vector(data)
            player.change_speed(vector)
        except:
            pass
    for id, player in players_items:
        player.coords_update()
    for id, player in players_items:
        koef = WIDTH / PLAY_WIDTH
        x = player.x * koef
        y = player.y * koef
        size = player.size * koef
        pygame.draw.circle(screen, player.color, (x, y), size)
        pygame.font.init()
        font = pygame.font.SysFont(None, 15)
        text = font.render(player.name, True, 'black')
        screen.blit(text, (x - text.get_width() // 2, y - size - text.get_height() - 2))
    visible_players = {}
    for id, player in players_items:
        visible_players[id] = []
    # for id, player in players_items:
    pairs = list(players_items)
    for i in range(0, len(pairs)):
        for j in range(i + 1, len(pairs)):
            hero1: LocalPlayer = pairs[i][1]
            hero2: LocalPlayer = pairs[j][1]
            dist_x = hero2.x - hero1.x
            dist_y = hero2.y - hero1.y
            print(1, visible_players)
            if abs(dist_x) < 400 + hero2.size and abs(dist_y) < 300 + hero2.size:
                x_ = round(dist_x)
                y_ = round(dist_y)
                size_ = round(hero2.size)
                name_ = hero2.name
                color_ = hero2.color
                msg_ = f'{x_},{y_},{size_},{name_},{color_}'
                visible_players[hero1.id].append(msg_)
            print(2, visible_players)
            if abs(dist_x) < 400 + hero1.size and abs(dist_y) < 300 + hero1.size:
                x_ = -round(dist_x)
                y_ = -round(dist_y)
                size_ = round(hero1.size)
                name_ = hero1.name
                color_ = hero1.color
                msg_ = f'{x_},{y_},{size_},{name_},{color_}'
                visible_players[hero2.id].append(msg_)
            print(3, visible_players)
    for id, player in players_items:
        visible_players[id] = '<' + ';'.join(visible_players[id]) + '>'
    for id, player in players_items:
        try:
            msg=f'{visible_players[id]}|<{player.x},{player.y}>'
            player.sock.send(msg.encode())
        except:
            player.sock.close()
            players.pop(id)
    clock.tick(FPS)
    pygame.display.flip()

import socket
import pygame
import tkinter
from tkinter import ttk
import tkinter.messagebox
import time


# Окно логина
def get_color(event):
    global color
    color = color_combobox.get()
    button.config(background=color)


def login():
    global name
    name = name_entry.get()
    if name and color:
        screen.destroy()
        screen.quit()
    else:
        tkinter.messagebox.showerror(title='Oшибка', message='Вы не выбрали цвет или не ввели имя')


def get_players(data: str):
    print(data.count('<'))
    print(data)
    players = []
    if data.startswith('<') and data.endswith('>') and data.count('<') == 1 and data.count('>') == 1 and len(data) > 2:
        data = data.strip('<>')
        for player in data.split(';'):
            player = player.split(',')
            player_coords = list(map(float, player[:3]))
            players.append(player_coords + player[3:])
    return players


def get_coords_server(data: str):
    print(data.count('<'))
    print(data)
    if data.startswith('<') and data.endswith('>') and data.count('<') == 1 and data.count('>') == 1 and len(data) > 2:
        data = data.strip('<>')
        player_coords = data.split(',')
        player_coords = list(map(float, player_coords))
        # players.append(player_coords + player[3:])
        return player_coords
    return []


name = ''
color = ''
colors = ['Maroon', 'DarkRed', 'FireBrick', 'Red', 'Salmon', 'Tomato', 'Coral', 'OrangeRed', 'Chocolate', 'SandyBrown',
          'DarkOrange', 'Orange', 'DarkGoldenrod', 'Goldenrod', 'Gold', 'Olive', 'Yellow', 'YellowGreen', 'GreenYellow',
          'Chartreuse', 'LawnGreen', 'Green', 'Lime', 'SpringGreen', 'MediumSpringGreen', 'Turquoise',
          'LightSeaGreen', 'MediumTurquoise', 'Teal', 'DarkCyan', 'Aqua', 'Cyan', 'DeepSkyBlue',
          'DodgerBlue', 'RoyalBlue', 'Navy', 'DarkBlue', 'MediumBlue']
screen = tkinter.Tk()
screen.title('Логин')
screen.geometry('300x200')
name_label = tkinter.Label(screen, text='Введите ваше имя:')
name_entry = tkinter.Entry(screen)
color_label = tkinter.Label(screen, text='Выберите ваш цвет:')
color_combobox = ttk.Combobox(screen, values=colors, textvariable=color)
button = tkinter.Button(screen, text='OK', command=login)
name_label.pack()
name_entry.pack()
color_label.pack()
color_combobox.pack()
button.pack()
color_combobox.bind('<<ComboboxSelected>>', get_color)
screen.mainloop()
# Интерфейс
WIDTH = 800
HEIGHT = 600
TITLE = 'Бактерия'
CC = (400, 300)
size = 50
old = (0, 0)
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(TITLE)
# Подключение
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
sock.connect(('localhost', 10000))
msg = f'<{name},{color}>'
sock.send(msg.encode())  # отправляет данные
time.sleep(2)
k = True
while k:
    screen.fill('green')
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            k = False
    if pygame.mouse.get_focused():
        x, y = pygame.mouse.get_pos()
        vector = (x - CC[0], y - CC[1])
        lenv = (vector[0] ** 2 + vector[1] ** 2) ** (1 / 2)
        if lenv <= size:
            vector = (0, 0)
        if vector != old:
            old = vector
            vector = (vector[0] / lenv, vector[1] / lenv)
            msg = f'<{vector[0]},{vector[1]},{lenv}>'
            sock.send(msg.encode())  # отправляет данные
    data = sock.recv(1024).decode()
    data = data.split('|')
    players = get_players(data[0])
    print(get_coords_server(data[1]))
    player_coords = get_coords_server(data[1])
    if player_coords != []:
        pygame.draw.rect(screen, 'darkgreen', [CC[0]-player_coords[0], CC[1]-player_coords[1], 5000, 5000])
    print(players)
    for player in players:
        pygame.draw.circle(screen, player[4], (player[0] + WIDTH // 2, player[1] + HEIGHT // 2), player[2])
        pygame.font.init()
        font = pygame.font.SysFont(None, 15)
        text_n2 = font.render(player[3], True, 'black')
        screen.blit(text_n2, (
            player[0] + WIDTH // 2 - text_n2.get_width() // 2,
            player[1] + HEIGHT // 2 - size - text_n2.get_height() - 2))
    pygame.draw.circle(screen, color, CC, size)
    pygame.font.init()
    font = pygame.font.SysFont(None, 15)
    text_n1 = font.render(name, True, 'black')
    screen.blit(text_n1, (CC[0] - text_n1.get_width() // 2, CC[1] - size - text_n1.get_height() - 2))
    pygame.display.flip()



from math import sin
from p5 import *

x = 0  # starting position of the snake

player_name = input("What's your name? ").strip() or "friend"
color_choices = {
    "1": "orange",
    "2": "green",
    "3": "blue",
    "4": "purple",
    "5": "yellow",
    "6": "cyan",
}

print(f"Hi, {player_name}!")
print("Choose a snake color:")
for number, color in color_choices.items():
    print(f"{number}. {color.title()}")

while True:
    color_choice = input(f"{player_name}, enter a number from 1 to 6: ").strip()
    if color_choice in color_choices:
        snake_color = color_choices[color_choice]
        break
    print(f"Please choose one of the listed colors, {player_name}.")


def setup():
    size(100000000000, 100000000)  # set the size of the window
    no_stroke()

def draw():
    global x
    offset = sin(x * 0.1) * 5
    background('black')
    fill(snake_color)
    circle(200+x, 200+offset, 50)  # draw the snake's head
    circle(165+x, 200-offset, 40)  # draw the snake's body
    circle(135+x, 200+offset, 40)  # draw the snake's middle section
    circle(105+x, 200-offset, 40)   # draw the snake's tail
    circle(75+x, 200+offset, 30)   # draw the snake's tail end
    fill('white')
    circle(200+x, 195+offset, 20)  # draw the snake's eye
    fill('Black')
    circle(200+x, 195+offset, 15    )  # draw the snake's eye
    fill('red')
    triangle(219+x, 202+offset, 219+x, 206+offset, 241+x, 204+offset)
    triangle(238+x, 204+offset, 247+x, 199+offset, 243+x, 205+offset)
    triangle(238+x, 204+offset, 243+x, 203+offset, 247+x, 209+offset)
    x += 2   # increase x by 2

run()

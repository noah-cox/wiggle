

from math import sin
from p5 import *

x = 0  # starting position of the snake
CANVAS_WIDTH = 800
CANVAS_HEIGHT = 600
BORDER_WIDTH = 6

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
    size(CANVAS_WIDTH, CANVAS_HEIGHT)
    no_stroke()

def draw():
    global x
    offset = sin(x * 0.1) * 5
    background('black')
    no_stroke()
    fill('white')
    rect(0, 0, CANVAS_WIDTH, BORDER_WIDTH)
    rect(0, CANVAS_HEIGHT - BORDER_WIDTH, CANVAS_WIDTH, BORDER_WIDTH)
    rect(0, 0, BORDER_WIDTH, CANVAS_HEIGHT)
    rect(CANVAS_WIDTH - BORDER_WIDTH, 0, BORDER_WIDTH, CANVAS_HEIGHT)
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
    snake_left = x + 60
    snake_right = x + 247
    snake_top = min(175 + offset, 180 - offset)
    snake_bottom = max(225 + offset, 220 - offset)
    if (
        snake_left <= BORDER_WIDTH
        or snake_right >= CANVAS_WIDTH - BORDER_WIDTH
        or snake_top <= BORDER_WIDTH
        or snake_bottom >= CANVAS_HEIGHT - BORDER_WIDTH
    ):
        print("Game over! The snake hit the edge.")
        no_loop()
    else:
        x += 2   # increase x by 2

run()

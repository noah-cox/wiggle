from math import sin
from p5 import *

x = 0  # starting position of the snake


def setup():
    size(400, 400)
    background('green')
    no_stroke()

def draw():
    fill('orange')
    circle(200, 200, 50)  # draw the snake's head


run()

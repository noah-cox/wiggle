

import random
from math import sin
from p5 import *

# Window, movement, and drawing settings.
CANVAS_WIDTH = 1900
CANVAS_HEIGHT = 900
BORDER_WIDTH = 6
SCOREBOARD_HEIGHT = 70
SNAKE_STEP = 20
MOVE_EVERY = 5
FOOD_SIZE = 50
SEGMENT_SIZES = (50, 40, 40, 40, 30)
TURN_DIRECTIONS = {
    "w": (0, -1),
    "s": (0, 1),
    "a": (-1, 0),
    "d": (1, 0),
    "UP": (0, -1),
    "DOWN": (0, 1),
    "LEFT": (-1, 0),
    "RIGHT": (1, 0),
}

# Each body position is an (x, y) pair; the first position is the head.
segments = [(200, 200), (165, 200), (135, 200), (105, 200), (75, 200)]
direction = (1, 0)
move_counter = 0
animation_time = 0
game_over = False
score_font = None


def create_food(snake_positions):
    """Choose a grid-aligned food spot that is inside the border and clear."""
    wall_margin = BORDER_WIDTH + SEGMENT_SIZES[0] / 2 + 5
    # Match the head's grid offset so the snake can land exactly on the food.
    grid_x = snake_positions[0][0] % SNAKE_STEP
    grid_y = snake_positions[0][1] % SNAKE_STEP
    x_positions = [
        x
        for x in range(grid_x, CANVAS_WIDTH, SNAKE_STEP)
        if wall_margin < x < CANVAS_WIDTH - wall_margin
    ]
    y_positions = [
        y
        for y in range(grid_y, CANVAS_HEIGHT, SNAKE_STEP)
        if SCOREBOARD_HEIGHT + wall_margin < y < CANVAS_HEIGHT - wall_margin
    ]
    free_cells = []
    for x in x_positions:
        for y in y_positions:
            # Keep the food from overlapping any part of the snake.
            food_clear = all(
                (x - segment_x) ** 2 + (y - segment_y) ** 2
                >= (
                    (SEGMENT_SIZES[min(index, len(SEGMENT_SIZES) - 1)] + FOOD_SIZE)
                    / 2
                    + 5
                )
                ** 2
                for index, (segment_x, segment_y) in enumerate(snake_positions)
            )
            if food_clear:
                free_cells.append((x, y))

    return random.choice(free_cells) if free_cells else None


food = create_food(segments)
score = 0

# Ask for the player's name and a valid snake color before opening the game.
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
print("Welcome to Snake! The goal is to eat the red apples and grow as long as possible.")
print("Use W, A, S, and D or the arrow keys to change the snake's direction.")
print("Choose a snake color:")
for number, color in color_choices.items():
    print(f"{number}. {color.title()}")

while True:
    color_choice = input(f"{player_name}, enter a number from 1 to 6: ").strip()
    if color_choice in color_choices:
        snake_color = color_choices[color_choice]
        break
    print(f"Please choose one of the listed colors, {player_name}.")



# p5 calls setup once to create the game window.
def setup():
    global score_font

    size(CANVAS_WIDTH, CANVAS_HEIGHT)
    no_stroke()
    score_font = create_font("DejaVuSans.ttf", 30)


# p5 repeatedly calls draw to update and display each frame.
def draw():
    global animation_time, food, game_over, move_counter, score

    # Show the final score and stop updating after a collision.
    if game_over:
        background('black')
        fill('red')
        text_align(CENTER, CENTER)
        text_font(create_font("DejaVuSans.ttf", 72))
        text_leading(20)
        text(
            f"GAME OVER\nYOUR SCORE: {score}\n",
            CANVAS_WIDTH / 2,
            CANVAS_HEIGHT / 2,
        )
        no_loop()
        return

    animation_time += 1
    move_counter += 1
    # Move the snake every few frames to control its speed.
    if move_counter >= MOVE_EVERY:
        move_counter = 0
        direction_x, direction_y = direction
        head_x, head_y = segments[0]
        next_head = (
            head_x + direction_x * SNAKE_STEP,
            head_y + direction_y * SNAKE_STEP,
        )
        # End the game if the next head position hits a wall or the body.
        wall_margin = BORDER_WIDTH + SEGMENT_SIZES[0] / 2 + 5
        if (
            next_head[0] <= wall_margin
            or next_head[0] >= CANVAS_WIDTH - wall_margin
            or next_head[1] <= SCOREBOARD_HEIGHT + wall_margin
            or next_head[1] >= CANVAS_HEIGHT - wall_margin
            or next_head in segments[:-1]
        ):
            game_over = True
        else:
            # Add the new head. Keep the tail only when food was eaten (growth).
            segments.insert(0, next_head)
            if next_head == food:
                score += 1
                food = create_food(segments)
            else:
                segments.pop()

    # Clear the previous frame and redraw the border.
    background('black')
    no_stroke()
    fill('white')
    rect(0, SCOREBOARD_HEIGHT, CANVAS_WIDTH, BORDER_WIDTH)
    rect(0, CANVAS_HEIGHT - BORDER_WIDTH, CANVAS_WIDTH, BORDER_WIDTH)
    rect(0, SCOREBOARD_HEIGHT, BORDER_WIDTH, CANVAS_HEIGHT - SCOREBOARD_HEIGHT)
    rect(
        CANVAS_WIDTH - BORDER_WIDTH,
        SCOREBOARD_HEIGHT,
        BORDER_WIDTH,
        CANVAS_HEIGHT - SCOREBOARD_HEIGHT,
    )

    # Keep the scoreboard above the playfield's top border.
    fill('white')
    text_align(CENTER, CENTER)
    text_font(score_font)
    text_leading(10)
    scoreboard_text_y = SCOREBOARD_HEIGHT / 2 - 6
    text(f"SCORE: {score}\n", CANVAS_WIDTH * 5/7, scoreboard_text_y)

    # fill('white')
    # text_align(LEFT, CENTER)
    # text_font(score_font)
    # text_leading(10)
    text("WIGGLE SNAKE 1P\n", CANVAS_WIDTH * 1/7, scoreboard_text_y)

    text("WHO CAN EAT THE MOST?\n", CANVAS_WIDTH * 2/5, scoreboard_text_y)

    text(
        f"PLAYER: {player_name.upper()}\n",
        CANVAS_WIDTH * 6/7,
        scoreboard_text_y,
    )

    # Draw the apple before the snake.
    if food is not None:
        fill('red')
        circle(food[0], food[1], FOOD_SIZE)

    # Draw each body segment, adding a small wave for the wiggle effect.
    fill(snake_color)
    direction_x, direction_y = direction
    # A perpendicular direction places the eyes on either side of the head.
    perpendicular_x, perpendicular_y = direction_y, -direction_x
    head_draw_x, head_draw_y = segments[0]
    for index, (segment_x, segment_y) in enumerate(segments):
        diameter = SEGMENT_SIZES[min(index, len(SEGMENT_SIZES) - 1)]
        offset = sin(animation_time * 0.1 - index * 0.7) * 5
        if direction_x:
            segment_y += offset
        else:
            segment_x += offset
        circle(segment_x, segment_y, diameter)
        if index == 0:
            head_draw_x, head_draw_y = segment_x, segment_y

    # Draw the eyes and forked tongue relative to the head's direction.
    fill('white')
    eye_x = head_draw_x + perpendicular_x * 12
    eye_y = head_draw_y + perpendicular_y * 12
    other_eye_x = head_draw_x - perpendicular_x * 12
    other_eye_y = head_draw_y - perpendicular_y * 12
    circle(eye_x, eye_y, 18)
    circle(other_eye_x, other_eye_y, 18)
    fill('Black')
    circle(eye_x + direction_x * 3, eye_y + direction_y * 3, 12)
    circle(other_eye_x + direction_x * 3, other_eye_y + direction_y * 3, 12)

    fill('red')
    tongue_x = head_draw_x + direction_x * 21
    tongue_y = head_draw_y + direction_y * 21
    tip_x = head_draw_x + direction_x * 40
    tip_y = head_draw_y + direction_y * 40
    triangle(
        tongue_x + perpendicular_x * 3,
        tongue_y + perpendicular_y * 3,
        tongue_x - perpendicular_x * 3,
        tongue_y - perpendicular_y * 3,
        tip_x,
        tip_y,
    )
    triangle(
        tip_x,
        tip_y,
        tip_x + direction_x * 9 + perpendicular_x * 5,
        tip_y + direction_y * 9 + perpendicular_y * 5,
        tip_x + direction_x * 6 + perpendicular_x * 2,
        tip_y + direction_y * 6 + perpendicular_y * 2,
    )
    triangle(
        tip_x,
        tip_y,
        tip_x + direction_x * 9 - perpendicular_x * 5,
        tip_y + direction_y * 9 - perpendicular_y * 5,
        tip_x + direction_x * 6 - perpendicular_x * 2,
        tip_y + direction_y * 6 - perpendicular_y * 2,
    )


# Change direction when a WASD or arrow key is pressed.
def key_pressed(event):
    global direction

    # Letter keys provide text; arrow keys provide a key name instead.
    key = event.key.text.lower() or event.key.name
    next_direction = TURN_DIRECTIONS.get(key)
    # Ignore a direct reversal so the snake cannot turn back into itself.
    if next_direction and next_direction != (-direction[0], -direction[1]):
        direction = next_direction


# Start the p5 sketch.
run()

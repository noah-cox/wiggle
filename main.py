

import argparse
import json
import random
from math import sin
from pathlib import Path

import glfw
from p5 import *
from p5.sketch.userspace import p5 as p5_runtime

# Window, movement, and drawing settings.
CANVAS_WIDTH = 1900
CANVAS_HEIGHT = 900
BORDER_WIDTH = 6
SCOREBOARD_HEIGHT = 120
SNAKE_STEP = 20
MOVE_EVERY = 5
FOOD_SIZE = 50
SEGMENT_SIZES = (50, 40, 40, 40, 30)
HIGH_SCORES_PATH = Path(__file__).with_name("high_scores.json")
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


def load_high_scores(path=HIGH_SCORES_PATH):
    try:
        stored_data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        stored_data = {}

    if not isinstance(stored_data, dict):
        raise ValueError(f"Invalid high-score data in {path}")

    if not isinstance(stored_data.get("players"), dict):
        players = {}
        for name, score in stored_data.items():
            if not isinstance(name, str) or type(score) is not int or score < 0:
                raise ValueError(f"Invalid legacy high-score data in {path}")
            player_key = name.casefold()
            players[player_key] = {
                "name": name,
                "high_score": score,
                "settings": {},
            }

        best_player = max(
            players.values(),
            key=lambda player: player["high_score"],
            default=None,
        )
        return {
            "general_high_score": best_player["high_score"] if best_player else 0,
            "general_high_score_player": best_player["name"] if best_player else None,
            "last_player": None,
            "players": players,
        }

    stored_players = stored_data["players"]
    if not isinstance(stored_players, dict):
        raise ValueError(f"Invalid player records in {path}")

    players = {}
    for player_key, player in stored_players.items():
        if not isinstance(player_key, str) or not isinstance(player, dict):
            raise ValueError(f"Invalid player record in {path}")
        name = player.get("name")
        player_score = player.get("high_score")
        settings = player.get("settings", {})
        if (
            not isinstance(name, str)
            or type(player_score) is not int
            or player_score < 0
            or not isinstance(settings, dict)
        ):
            raise ValueError(f"Invalid player record in {path}")
        normalized_key = player_key.casefold()
        if normalized_key in players:
            raise ValueError(f"Duplicate player record in {path}: {player_key}")
        players[normalized_key] = {
            "name": name,
            "high_score": player_score,
            "settings": settings,
        }

    general_high_score = stored_data.get("general_high_score", 0)
    general_player = stored_data.get("general_high_score_player")
    if type(general_high_score) is not int or general_high_score < 0:
        raise ValueError(f"Invalid general high score in {path}")
    if general_player is not None and not isinstance(general_player, str):
        raise ValueError(f"Invalid general high-score player in {path}")

    best_player = max(
        players.values(),
        key=lambda player: player["high_score"],
        default=None,
    )
    if best_player and best_player["high_score"] > general_high_score:
        general_high_score = best_player["high_score"]
        general_player = best_player["name"]

    last_player = stored_data.get("last_player")
    if last_player is not None:
        if not isinstance(last_player, str):
            raise ValueError(f"Invalid last player in {path}")
        last_player = last_player.casefold()
        if last_player not in players:
            raise ValueError(f"Unknown last player in {path}: {last_player}")

    return {
        "general_high_score": general_high_score,
        "general_high_score_player": general_player,
        "last_player": last_player,
        "players": players,
    }


def save_high_scores(high_scores, path=HIGH_SCORES_PATH):
    path.write_text(
        json.dumps(high_scores, indent=2) + "\n",
        encoding="utf-8",
    )


food = create_food(segments)
score = 0

high_scores = load_high_scores()
color_choices = {
    "1": ("Light orange", "#FFB347"),
    "2": ("Dark orange", "#CC5500"),
    "3": ("Light green", "#90EE90"),
    "4": ("Dark green", "#006400"),
    "5": ("Light blue", "#87CEFA"),
    "6": ("Dark blue", "#00008B"),
    "7": ("Light purple", "#D8BFD8"),
    "8": ("Dark purple", "#4B0082"),
    "9": ("Light yellow", "#FFFACD"),
    "10": ("Dark yellow", "#B8860B"),
    "11": ("Light cyan", "#E0FFFF"),
    "12": ("Dark cyan", "#008B8B"),
}
background_choices = {
    "1": ("Brown", "#A52A2A"),
    "2": ("Charcoal", "#202124"),
    "3": ("Navy", "#172554"),
    "4": ("Forest green", "#14532D"),
    "5": ("Plum", "#581C87"),
    "6": ("Dark teal", "#134E4A"),
}
speed_choices = {
    "1": ("Slow", 8),
    "2": ("Normal", 5),
    "3": ("Fast", 3),
    "4": ("Very fast", 1),
}

parser = argparse.ArgumentParser(description="Play Wiggle Snake.")
parser.add_argument("--name", metavar="NAME", help="use this player name")
parser.add_argument(
    "--same-settings",
    action="store_true",
    help="reuse the saved player, color, background, and speed settings",
)
args = parser.parse_args()
if args.name is not None and not args.name.strip():
    parser.error("--name cannot be empty")

if args.name is not None:
    player_name = args.name.strip()
elif args.same_settings:
    player_key = high_scores["last_player"]
    if player_key is None:
        raise SystemExit(
            "No saved player settings yet. Run once without --same-settings first."
        )
    player_name = high_scores["players"][player_key]["name"]
else:
    player_name = input("What's your name? ").strip() or "friend"

player_key = player_name.casefold()
player_profile = high_scores["players"].get(player_key)
if args.same_settings:
    if player_profile is None:
        raise SystemExit(
            f"No saved settings for {player_name!r}. "
            "Run once without --same-settings first."
        )

    settings = player_profile["settings"]
    snake_color = settings.get("snake_color")
    background_color = settings.get("background_color")
    saved_move_every = settings.get("move_every")
    valid_snake_colors = {value for _, value in color_choices.values()}
    valid_background_colors = {value for _, value in background_choices.values()}
    valid_speeds = {value for _, value in speed_choices.values()}
    if (
        not isinstance(snake_color, str)
        or not isinstance(background_color, str)
        or type(saved_move_every) is not int
        or snake_color not in valid_snake_colors
        or background_color not in valid_background_colors
        or saved_move_every not in valid_speeds
    ):
        raise SystemExit(
            f"Saved settings for {player_name!r} are incomplete or invalid. "
            "Run once without --same-settings to choose settings again."
        )
    MOVE_EVERY = saved_move_every
    print(f"Reusing saved settings for {player_name}.")
else:
    print(f"Hi, {player_name}!")
    print("Welcome to Snake! The goal is to eat the red apples and grow as long as possible.")
    print("Use W, A, S, and D or the arrow keys to change the snake's direction.")

    print("Choose a snake color:")
    for number, (color_name, _) in color_choices.items():
        print(f"{number}. {color_name}")

    while True:
        color_choice = input(
            f"{player_name}, enter a number from 1 to {len(color_choices)}: "
        ).strip()
        if color_choice in color_choices:
            snake_color = color_choices[color_choice][1]
            break
        print(f"Please choose one of the listed colors, {player_name}.")

    print("Choose a background color:")
    for number, (color_name, _) in background_choices.items():
        print(f"{number}. {color_name}")

    while True:
        background_choice = input(
            f"{player_name}, enter a number from 1 to {len(background_choices)}: "
        ).strip()
        if background_choice in background_choices:
            background_color = background_choices[background_choice][1]
            break
        print(f"Please choose one of the listed colors, {player_name}.")

    print("Choose a speed:")
    for number, (speed_name, _) in speed_choices.items():
        print(f"{number}. {speed_name}")

    while True:
        speed_choice = input(
            f"{player_name}, enter a number from 1 to {len(speed_choices)}: "
        ).strip()
        if speed_choice in speed_choices:
            MOVE_EVERY = speed_choices[speed_choice][1]
            break
        print(f"Please choose one of the listed speeds, {player_name}.")

    if player_profile is None:
        player_profile = {
            "name": player_name,
            "high_score": 0,
            "settings": {},
        }
        high_scores["players"][player_key] = player_profile
    else:
        player_profile["name"] = player_name

    player_profile["settings"] = {
        "snake_color": snake_color,
        "background_color": background_color,
        "move_every": MOVE_EVERY,
    }

high_scores["last_player"] = player_key
save_high_scores(high_scores)
high_score = player_profile["high_score"]
general_high_score = high_scores["general_high_score"]
general_high_score_player = high_scores["general_high_score_player"]
player_display_name = player_name.upper()
if len(player_display_name) > 18:
    player_display_name = f"{player_display_name[:15]}..."
print(f"Your personal high score is {high_score}.")
print(f"General high score is {general_high_score}.")

# p5 calls setup once to create the game window.
def setup():
    global score_font

    size(CANVAS_WIDTH, CANVAS_HEIGHT)
    glfw.maximize_window(p5_runtime.sketch._backend._id)
    no_stroke()
    score_font = create_font("DejaVuSans.ttf", 24)


def draw_game_over():
    background('lightgreen')
    fill('red')
    text_align(CENTER, CENTER)
    text_font(create_font("DejaVuSans.ttf", 72))
    text_leading(20)
    text(
        f"GAME OVER\nYOUR SCORE: {score}\nPERSONAL BEST: {high_score}\n"
        f"GENERAL BEST: {general_high_score}\n",
        CANVAS_WIDTH / 2,
        CANVAS_HEIGHT / 2,
    )


# p5 repeatedly calls draw to update and display each frame.
def draw():
    global animation_time, food, game_over, general_high_score
    global general_high_score_player, high_score, move_counter, score

    # Show the final score and stop updating after a collision.
    if game_over:
        draw_game_over()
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
                new_record = False
                if score > high_score:
                    high_score = score
                    player_profile["high_score"] = high_score
                    new_record = True
                if score > general_high_score:
                    general_high_score = score
                    general_high_score_player = player_name
                    high_scores["general_high_score"] = general_high_score
                    high_scores["general_high_score_player"] = (
                        general_high_score_player
                    )
                    new_record = True
                if new_record:
                    save_high_scores(high_scores)
                food = create_food(segments)
            else:
                segments.pop()

    if game_over:
        draw_game_over()
        no_loop()
        return

    # Clear the previous frame and redraw the border.
    background(background_color)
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
    scoreboard_left_x = CANVAS_WIDTH / 4
    scoreboard_right_x = CANVAS_WIDTH * 3 / 4
    scoreboard_top_y = SCOREBOARD_HEIGHT / 4
    scoreboard_bottom_y = SCOREBOARD_HEIGHT * 3 / 4
    text(
        "WIGGLE SNAKE 1P\n",
        scoreboard_left_x,
        scoreboard_top_y,
    )
    text(
        f"PLAYER: {player_display_name}\n",
        scoreboard_right_x,
        scoreboard_top_y,
    )
    text(
        f"SCORE: {score}  BEST: {max(score, high_score)}\n",
        scoreboard_left_x,
        scoreboard_bottom_y,
    )
    text(
        f"GENERAL BEST: {general_high_score}\n",
        scoreboard_right_x,
        scoreboard_bottom_y,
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

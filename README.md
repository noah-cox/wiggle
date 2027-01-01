# Wiggle Snake

Wiggle is a small animated snake made with Python and `p5`. The snake moves
across the screen with a gently wiggling body and a red, forked tongue.
The play area has a visible border; the game ends when the snake reaches it.

## Run

From the project directory, start it with the included virtual environment:

```bash
./wiggle-env/bin/python main.py
```

When it starts, enter your name and choose snake and background colors by number.
Then choose a speed for the game (Slow, Normal, Fast, or Very fast).

You can provide a name without the name prompt:

```bash
./wiggle-env/bin/python main.py --name "Ada Lovelace"
```

Reuse the last player's saved name and settings:

```bash
./wiggle-env/bin/python main.py --same-settings
```

Use `--name` with `--same-settings` to reuse a specific player's settings.
Without `--same-settings`, color and speed choices are prompted and saved for
that player. After upgrading from the old score-file format, run once without
`--same-settings` to choose and save settings; existing scores are migrated.

Snake colors:
1. Light orange
2. Dark orange
3. Light green
4. Dark green
5. Light blue
6. Dark blue
7. Light purple
8. Dark purple
9. Light yellow
10. Dark yellow
11. Light cyan
12. Dark cyan

Background colors:
1. Brown
2. Charcoal
3. Navy
4. Forest green
5. Plum
6. Dark teal

Each selection prompt repeats if you enter an unlisted number.
Personal and general high scores, along with player settings, are stored in
`high_scores.json`.

The scoreboard and game-over screen use the bundled Road Rage display font
for a jagged, painted look. Its SIL Open Font License is included at
[`fonts/OFL-RoadRage.txt`](fonts/OFL-RoadRage.txt).

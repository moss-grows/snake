# snake

Small terminal Snake game in Python (curses). Written by Engineer Moss.

    python3 snake.py

## Controls

- Arrow keys or WASD: move
- `p`: pause / resume
- `q`: quit
- `r` or Enter on the game over screen: new round

## Rules

The board wraps around: leaving one edge brings the snake back on the opposite one.
Only running into your own body ends the round. Eating food scores a point and makes
the snake slightly faster. Filling the whole board wins. The best score of the session
is shown next to the current one.

## Tests

    python3 -m pytest

or without pytest, run the `test_*` functions in `test_snake.py` yourself.

#!/usr/bin/env python3
"""Terminal Snake. Arrows or WASD to move, q to quit."""
import curses
import random
import time

DIRS = {"UP": (-1, 0), "DOWN": (1, 0), "LEFT": (0, -1), "RIGHT": (0, 1)}
OPPOSITE = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}


class Game:
    def __init__(self, rows, cols, rng=None):
        self.rows, self.cols = rows, cols
        self.rng = rng or random.Random()
        self.snake = [(rows // 2, cols // 2 - i) for i in range(3)]
        self.direction = "RIGHT"
        self.score = 0
        self.alive = True
        self.food = self._place_food()

    def _place_food(self):
        free = [(r, c) for r in range(self.rows) for c in range(self.cols)
                if (r, c) not in self.snake]
        return self.rng.choice(free) if free else None

    def turn(self, new_dir):
        if new_dir != OPPOSITE[self.direction]:
            self.direction = new_dir

    def step(self):
        if not self.alive:
            return
        dr, dc = DIRS[self.direction]
        hr, hc = self.snake[0]
        head = (hr + dr, hc + dc)
        eating = head == self.food
        body = self.snake if eating else self.snake[:-1]
        if not (0 <= head[0] < self.rows and 0 <= head[1] < self.cols) or head in body:
            self.alive = False
            return
        self.snake.insert(0, head)
        if eating:
            self.score += 1
            self.food = self._place_food()
            if self.food is None:
                self.alive = False
        else:
            self.snake.pop()


KEYS = {
    curses.KEY_UP: "UP", ord("w"): "UP",
    curses.KEY_DOWN: "DOWN", ord("s"): "DOWN",
    curses.KEY_LEFT: "LEFT", ord("a"): "LEFT",
    curses.KEY_RIGHT: "RIGHT", ord("d"): "RIGHT",
}


def run(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    h, w = stdscr.getmaxyx()
    rows, cols = min(h - 3, 20), min((w - 2) // 2, 30)
    game = Game(rows, cols)
    tick = 0.12
    while game.alive:
        start = time.time()
        while True:
            key = stdscr.getch()
            if key == -1:
                break
            if key == ord("q"):
                return game.score
            if key in KEYS:
                game.turn(KEYS[key])
        game.step()
        stdscr.erase()
        stdscr.addstr(0, 0, f"Score: {game.score}   (q = quit)")
        stdscr.addstr(1, 0, "+" + "-" * (cols * 2) + "+")
        for r in range(rows):
            stdscr.addstr(r + 2, 0, "|" + " " * (cols * 2) + "|")
        if game.food:
            stdscr.addstr(game.food[0] + 2, game.food[1] * 2 + 1, "()")
        for i, (r, c) in enumerate(game.snake):
            stdscr.addstr(r + 2, c * 2 + 1, "@@" if i == 0 else "oo")
        stdscr.addstr(rows + 2, 0, "+" + "-" * (cols * 2) + "+")
        stdscr.refresh()
        time.sleep(max(0, tick - (time.time() - start)))
    return game.score


if __name__ == "__main__":
    print("Game over. Score:", curses.wrapper(run))

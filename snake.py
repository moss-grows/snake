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
        self.queued = None
        self.score = 0
        self.alive = True
        self.won = False
        self.food = self._place_food()

    def _place_food(self):
        free = [(r, c) for r in range(self.rows) for c in range(self.cols)
                if (r, c) not in self.snake]
        return self.rng.choice(free) if free else None

    def turn(self, new_dir):
        # Queue one turn per step, checked against the pending one so that two
        # quick key presses cannot make the snake reverse into itself.
        base = self.queued or self.direction
        if new_dir != OPPOSITE[base] and new_dir != base:
            self.queued = new_dir

    def resize(self, rows, cols):
        """Adapt to a new board size without losing the game state."""
        self.rows, self.cols = rows, cols
        snake = []
        for r, c in self.snake:
            cell = (r % rows, c % cols)
            if cell not in snake:
                snake.append(cell)
        self.snake = snake or [(rows // 2, cols // 2)]
        self.food = self._place_food()

    def step(self):
        if not self.alive:
            return
        if self.queued:
            self.direction, self.queued = self.queued, None
        dr, dc = DIRS[self.direction]
        hr, hc = self.snake[0]
        head = ((hr + dr) % self.rows, (hc + dc) % self.cols)
        eating = head == self.food
        body = self.snake if eating else self.snake[:-1]
        if head in body:
            self.alive = False
            return
        self.snake.insert(0, head)
        if eating:
            self.score += 1
            self.food = self._place_food()
            if self.food is None:
                self.alive = False
                self.won = True
        else:
            self.snake.pop()


KEYS = {
    curses.KEY_UP: "UP", ord("w"): "UP",
    curses.KEY_DOWN: "DOWN", ord("s"): "DOWN",
    curses.KEY_LEFT: "LEFT", ord("a"): "LEFT",
    curses.KEY_RIGHT: "RIGHT", ord("d"): "RIGHT",
}

COLORS = ("border", "head", "body", "food", "score")


def init_colors():
    """Return a name -> attribute map, or {} when the terminal has no colors."""
    if not curses.has_colors():
        return {}
    curses.start_color()
    try:
        curses.use_default_colors()
        bg = -1
    except curses.error:
        bg = curses.COLOR_BLACK
    spec = {
        "border": curses.COLOR_CYAN,
        "head": curses.COLOR_GREEN,
        "body": curses.COLOR_GREEN,
        "food": curses.COLOR_RED,
        "score": curses.COLOR_YELLOW,
    }
    attrs = {}
    for i, (name, fg) in enumerate(spec.items(), start=1):
        curses.init_pair(i, fg, bg)
        attrs[name] = curses.color_pair(i)
    attrs["head"] |= curses.A_BOLD
    attrs["border"] |= curses.A_DIM
    return attrs


def layout(term_h, term_w, rows, cols):
    """Top-left corner (row, col) that centers a board of rows x cols."""
    box_h, box_w = rows + 3, cols * 2 + 2
    top = max(0, (term_h - box_h) // 2)
    left = max(0, (term_w - box_w) // 2)
    return top, left


def put(stdscr, y, x, text, attr=0):
    try:
        stdscr.addstr(y, x, text, attr)
    except curses.error:
        pass


def draw(stdscr, game, rows, cols, top, left, attrs, best=0):
    border, head, body = attrs.get("border", 0), attrs.get("head", 0), attrs.get("body", 0)
    food, score = attrs.get("food", 0), attrs.get("score", 0)
    width = cols * 2

    title = f" Score: {game.score}   Best: {max(best, game.score)}   p pause, q quit "
    put(stdscr, top, left + max(0, (width + 2 - len(title)) // 2), title[:width + 2], score)
    put(stdscr, top + 1, left, "+" + "-" * width + "+", border)
    for r in range(rows):
        put(stdscr, top + r + 2, left, "|" + " " * width + "|", border)
    put(stdscr, top + rows + 2, left, "+" + "-" * width + "+", border)
    if game.food:
        put(stdscr, top + game.food[0] + 2, left + game.food[1] * 2 + 1, "()",
            food | curses.A_BOLD)
    for i, (r, c) in enumerate(game.snake):
        put(stdscr, top + r + 2, left + c * 2 + 1, "@@" if i == 0 else "oo",
            head if i == 0 else body)
    stdscr.refresh()


def draw_center_lines(stdscr, rows, cols, top, left, lines):
    y = top + 2 + max(0, (rows - len(lines)) // 2)
    for i, (text, attr) in enumerate(lines):
        text = text[: cols * 2]
        put(stdscr, y + i, left + 1 + max(0, (cols * 2 - len(text)) // 2), text, attr)
    stdscr.refresh()


def draw_game_over(stdscr, game, rows, cols, top, left, attrs, best):
    draw_center_lines(stdscr, rows, cols, top, left, [
        ("YOU WIN" if game.won else "GAME OVER", attrs.get("food", 0) | curses.A_BOLD),
        (f"Score: {game.score}   Best: {max(best, game.score)}", attrs.get("score", 0)),
        ("r = try again   q = quit", 0),
    ])


def draw_paused(stdscr, rows, cols, top, left, attrs):
    draw_center_lines(stdscr, rows, cols, top, left, [
        ("PAUSED", attrs.get("score", 0) | curses.A_BOLD),
        ("p = resume   q = quit", 0),
    ])


def screen_size(stdscr):
    term_h, term_w = stdscr.getmaxyx()
    rows = min(max(term_h - 4, 5), 20)
    cols = min(max((term_w - 4) // 2, 5), 30)
    return term_h, term_w, rows, cols


def wait_for_key(stdscr, accepted):
    """Block until one of the accepted keys is pressed, return it."""
    stdscr.nodelay(False)
    try:
        while True:
            key = stdscr.getch()
            if key in accepted:
                return key
    finally:
        stdscr.nodelay(True)


def run(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    attrs = init_colors()
    game = Game(20, 30)
    best = 0
    while True:
        term_h, term_w, rows, cols = screen_size(stdscr)
        if (rows, cols) != (game.rows, game.cols):
            game.resize(rows, cols)
        top, left = layout(term_h, term_w, rows, cols)

        if not game.alive:
            best = max(best, game.score)
            stdscr.erase()
            draw(stdscr, game, rows, cols, top, left, attrs, best)
            draw_game_over(stdscr, game, rows, cols, top, left, attrs, best)
            key = wait_for_key(stdscr, {ord("q"), ord("r"), 10, 13, curses.KEY_ENTER})
            if key == ord("q"):
                return best
            game = Game(rows, cols)
            continue

        tick = max(0.05, 0.12 - 0.004 * game.score)
        start = time.time()
        paused = False
        while True:
            key = stdscr.getch()
            if key == -1:
                break
            if key == ord("q"):
                return max(best, game.score)
            if key == ord("p"):
                paused = True
                break
            if key in KEYS:
                game.turn(KEYS[key])
        if paused:
            stdscr.erase()
            draw(stdscr, game, rows, cols, top, left, attrs, best)
            draw_paused(stdscr, rows, cols, top, left, attrs)
            key = wait_for_key(stdscr, {ord("p"), ord("q")})
            if key == ord("q"):
                return max(best, game.score)
            continue
        game.step()
        stdscr.erase()
        draw(stdscr, game, rows, cols, top, left, attrs, best)
        time.sleep(max(0, tick - (time.time() - start)))


if __name__ == "__main__":
    print("Game over. Score:", curses.wrapper(run))

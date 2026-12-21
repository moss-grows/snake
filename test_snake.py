import random
from snake import Game

def make():
    return Game(10, 10, random.Random(1))

def test_moves_forward():
    g = make(); head = g.snake[0]; g.food = (0, 0); g.step()
    assert g.snake[0] == (head[0], head[1] + 1) and len(g.snake) == 3

def test_no_reverse():
    g = make(); g.turn("LEFT"); assert g.direction == "RIGHT"

def test_eat_grows():
    g = make(); hr, hc = g.snake[0]; g.food = (hr, hc + 1); g.step()
    assert g.score == 1 and len(g.snake) == 4 and g.food not in g.snake

def test_wraps_right_to_left():
    g = make(); g.food = (0, 0)
    hr, hc = g.snake[0]
    g.direction = "RIGHT"
    for _ in range(10 - hc):
        g.step()
        assert g.alive
    assert g.snake[0] == (hr, 0)

def test_wraps_vertically():
    g = make(); g.food = (0, 0)
    hr, hc = g.snake[0]
    g.direction = "DOWN"
    for _ in range(10 - hr):
        g.step()
        assert g.alive
    assert g.snake[0] == (0, hc)

def test_wrap_into_self_kills():
    g = make(); g.food = (0, 0)
    g.snake = [(5, 9), (5, 8), (5, 7), (6, 7), (6, 8), (6, 9), (5, 0), (6, 0)]
    g.direction = "RIGHT"; g.step()
    assert not g.alive

def test_self_collision():
    g = make(); g.food = (0, 0)
    g.snake = [(5, 5), (5, 4), (6, 4), (6, 5), (6, 6), (5, 6)]
    g.direction = "DOWN"; g.step()
    assert not g.alive

def test_tail_cell_is_free():
    g = make(); g.food = (0, 0)
    g.snake = [(5, 5), (5, 4), (6, 4), (6, 5)]
    g.direction = "DOWN"; g.step()
    assert g.alive

def test_layout_centers():
    from snake import layout
    # board 10x10 -> box 13 high, 22 wide in a 40x80 terminal
    assert layout(40, 80, 10, 10) == ((40 - 13) // 2, (80 - 22) // 2)

def test_layout_never_negative():
    from snake import layout
    assert layout(5, 10, 10, 10) == (0, 0)

def test_two_quick_turns_cannot_reverse():
    g = make(); g.turn("UP"); g.turn("DOWN"); g.step()
    assert g.alive and g.direction == "UP"

def test_win_sets_flag():
    g = Game(3, 3, random.Random(1))
    g.snake = [(1, 0), (1, 2), (2, 2), (2, 1), (2, 0), (0, 0), (0, 1), (0, 2)]
    g.direction = "RIGHT"; g.food = (1, 1); g.step()
    assert g.score == 1 and not g.alive and g.won and g.food is None

def test_resize_keeps_snake_and_food_off_it():
    g = make(); g.snake = [(9, 9), (9, 8), (9, 7)]; g.food = (0, 0)
    g.resize(5, 5)
    assert all(0 <= r < 5 and 0 <= c < 5 for r, c in g.snake)
    assert g.food not in g.snake and len(g.snake) == 3

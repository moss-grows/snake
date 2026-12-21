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

def test_wall_kills():
    g = make()
    for _ in range(10): g.step()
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
